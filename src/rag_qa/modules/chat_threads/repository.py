from uuid import UUID

from sqlalchemy import ColumnElement, and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.modules.chat_threads.enums import ThreadStatus
from rag_qa.modules.chat_threads.models import Thread


def _is_blank_thread() -> ColumnElement[bool]:
    return and_(
        Thread.status == ThreadStatus.IDLE,
        or_(Thread.title.is_(None), Thread.title == ""),
    )


class ThreadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, thread_id: UUID) -> Thread | None:
        return await self.session.get(Thread, thread_id)

    async def list_threads(self, offset: int, limit: int) -> tuple[list[Thread], int]:
        visible = ~_is_blank_thread()
        statement = (
            select(Thread)
            .where(visible)
            .order_by(Thread.updated_at.desc(), Thread.id.desc())
            .offset(offset)
            .limit(limit)
        )
        rows = await self.session.scalars(statement)
        count = select(func.count()).select_from(Thread).where(visible)
        total = (await self.session.execute(count)).scalar_one()
        return list(rows), total

    async def create_or_reuse_blank(self) -> Thread:
        statement = (
            select(Thread)
            .where(_is_blank_thread())
            .order_by(Thread.created_at.desc(), Thread.id.desc())
            .limit(1)
        )
        thread = await self.session.scalar(statement)
        if thread is None:
            thread = Thread()
            self.session.add(thread)
        return thread

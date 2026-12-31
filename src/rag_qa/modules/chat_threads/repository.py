from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.modules.chat_threads.models import Thread


class ThreadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, thread_id: UUID) -> Thread | None:
        return await self.session.get(Thread, thread_id)

    async def list_threads(self, offset: int, limit: int) -> tuple[list[Thread], int]:
        raise NotImplementedError

    async def create_or_reuse_blank(self) -> Thread:
        raise NotImplementedError

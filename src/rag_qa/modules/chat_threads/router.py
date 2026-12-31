from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.infra.database import get_session
from rag_qa.infra.redis_client import redis_client
from rag_qa.modules.chat_threads.repository import ThreadRepository
from rag_qa.modules.chat_threads.schema import ThreadDetail, ThreadListItem
from rag_qa.modules.chat_threads.service import ThreadService

router = APIRouter(prefix="/api/chat-threads", tags=["会话"])


def get_thread_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ThreadRepository:
    return ThreadRepository(session)


def get_thread_service(
    request: Request,
    repository: Annotated[ThreadRepository, Depends(get_thread_repository)],
) -> ThreadService:
    return ThreadService(repository, request.app.state.qa_graph, redis_client)


@router.post("", summary="创建或复用空白会话", response_class=Response)
async def create_or_reuse_thread(
    service: Annotated[ThreadService, Depends(get_thread_service)],
) -> None:
    await service.create_or_reuse_thread()


@router.get("", summary="获取会话列表", response_model=PageResult[ThreadListItem])
async def list_threads(
    pagination: Annotated[Pagination, Query()],
    service: Annotated[ThreadService, Depends(get_thread_service)],
) -> PageResult[ThreadListItem]:
    page = await service.list_threads(pagination.page, pagination.page_size)
    return PageResult[ThreadListItem].from_page(page, ThreadListItem.from_thread)


@router.get(
    "/{thread_id}",
    summary="获取会话详情",
    response_model=ThreadDetail,
)
async def get_thread(
    thread_id: str, service: Annotated[ThreadService, Depends(get_thread_service)]
) -> ThreadDetail:
    history = await service.get_thread(thread_id)
    return ThreadDetail.from_history(history)

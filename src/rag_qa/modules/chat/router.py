from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

from rag_qa.common.dto import ThreadEvent
from rag_qa.infra.redis_client import redis_client
from rag_qa.modules.chat.schema import ChatRequest, ChatResponse
from rag_qa.modules.chat.service import ChatService
from rag_qa.modules.chat_threads.repository import ThreadRepository
from rag_qa.modules.chat_threads.router import get_thread_repository

router = APIRouter(prefix="/api/chat", tags=["会话"])


def get_chat_service(
    request: Request,
    repository: Annotated[ThreadRepository, Depends(get_thread_repository)],
) -> ChatService:
    return ChatService(repository, redis_client, request.app.state.background_queues)


@router.post(
    "/{thread_id}",
    summary="提交问题",
    response_model=ChatResponse,
)
async def submit_question(
    thread_id: str,
    question: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> ChatResponse:
    await service.submit_question(thread_id, question.content)
    return ChatResponse(thread_id=thread_id)


@router.get(
    "/stream/{thread_id}",
    summary="读取回答流",
    response_class=EventSourceResponse,
)
async def stream_thread_events(
    thread_id: str, service: Annotated[ChatService, Depends(get_chat_service)]
) -> AsyncIterator[ServerSentEvent]:
    events: AsyncIterator[ThreadEvent] = await service.stream_thread_events(thread_id)
    async for item in events:
        yield ServerSentEvent(event=item.event.value, data=item.data)

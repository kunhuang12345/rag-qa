from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

from rag_qa.common.dto import ThreadEvent
from rag_qa.common.thread_event_stream import thread_event_stream
from rag_qa.modules.chat.schema import ChatRequest, ChatResponse
from rag_qa.modules.chat.service import ChatService
from rag_qa.modules.chat_threads.repository import ThreadRepository
from rag_qa.modules.chat_threads.router import get_thread_repository

router = APIRouter(prefix="/api/chat", tags=["会话"])


def get_chat_service(
    request: Request,
    repository: Annotated[ThreadRepository, Depends(get_thread_repository)],
) -> ChatService:
    return ChatService(repository, thread_event_stream, request.app.state.background_queues)


@router.post(
    "/{thread_id}",
    summary="提交问题",
    response_model=ChatResponse,
)
async def submit_question(
    thread_id: UUID,
    question: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> ChatResponse:
    await service.submit_question(thread_id, question.content)
    return ChatResponse(thread_id=str(thread_id))


async def get_thread_events(
    thread_id: UUID,
    service: Annotated[ChatService, Depends(get_chat_service)],
) -> AsyncIterator[ThreadEvent]:
    return await service.stream_thread_events(thread_id)


@router.get(
    "/stream/{thread_id}",
    summary="读取回答流",
    response_class=EventSourceResponse,
)
async def stream_thread_events(
    events: Annotated[AsyncIterator[ThreadEvent], Depends(get_thread_events)],
) -> AsyncIterator[ServerSentEvent]:
    async for item in events:
        yield ServerSentEvent(event=item.event.value, data=item.data)

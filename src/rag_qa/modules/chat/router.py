from fastapi import APIRouter

from rag_qa.modules.chat.schema import ChatRequest, ChatResponse, EventStreamResponse

router = APIRouter(prefix="/api/chat", tags=["会话"])


@router.post(
    "/{thread_id}",
    summary="提交问题",
    response_model=ChatResponse,
)
async def submit_question(thread_id: str, question: ChatRequest) -> None:
    pass


@router.get(
    "/stream/{thread_id}",
    summary="读取回答流",
    response_class=EventStreamResponse,
)
async def stream_thread_events(thread_id: str) -> None:
    pass

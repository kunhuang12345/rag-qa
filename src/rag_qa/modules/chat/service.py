from collections.abc import AsyncIterator

from fastapi.sse import ServerSentEvent
from redis.asyncio import Redis

from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.modules.chat.schema import ChatRequest, ChatResponse
from rag_qa.modules.chat_threads.repository import ThreadRepository


class ChatService:
    def __init__(
        self, repository: ThreadRepository, redis: Redis, queues: BackgroundQueueManager
    ) -> None:
        self.repository = repository
        self.redis = redis
        self.queues = queues

    async def submit_question(self, thread_id: str, question: ChatRequest) -> ChatResponse:
        raise NotImplementedError

    async def stream_thread_events(self, thread_id: str) -> AsyncIterator[ServerSentEvent]:
        raise NotImplementedError

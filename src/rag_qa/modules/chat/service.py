from collections.abc import AsyncIterator

from redis.asyncio import Redis

from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.background_jobs.qa.constants import QueueConstants, TaskConstants
from rag_qa.common.dto import ThreadEvent
from rag_qa.modules.chat_threads.repository import ThreadRepository


class ChatService:
    def __init__(
        self, repository: ThreadRepository, redis: Redis, queues: BackgroundQueueManager
    ) -> None:
        self.repository = repository
        self.redis = redis
        self.queues = queues

    async def submit_question(self, thread_id: str, question: str) -> None:
        _ = await self.queues.enqueue(
            QueueConstants.NAME,
            TaskConstants.STREAM_ANSWER,
            thread_id=thread_id,
            question=question,
        )

    async def stream_thread_events(self, thread_id: str) -> AsyncIterator[ThreadEvent]:
        raise NotImplementedError

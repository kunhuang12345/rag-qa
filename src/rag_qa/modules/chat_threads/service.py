from langgraph.graph.state import CompiledStateGraph
from redis.asyncio import Redis

from rag_qa.common.dto import Page
from rag_qa.modules.chat_threads.dto import ThreadHistory
from rag_qa.modules.chat_threads.models import Thread
from rag_qa.modules.chat_threads.repository import ThreadRepository


class ThreadService:
    def __init__(
        self, repository: ThreadRepository, qa_graph: CompiledStateGraph, redis: Redis
    ) -> None:
        self.repository = repository
        self.qa_graph = qa_graph
        self.redis = redis

    async def create_or_reuse_thread(self) -> None:
        raise NotImplementedError

    async def list_threads(self, page: int, page_size: int) -> Page[Thread]:
        raise NotImplementedError

    async def get_thread(self, thread_id: str) -> ThreadHistory:
        raise NotImplementedError

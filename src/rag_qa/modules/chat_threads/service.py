from langgraph.graph.state import CompiledStateGraph
from redis.asyncio import Redis

from rag_qa.common.schema import PageResult, Pagination
from rag_qa.modules.chat_threads.repository import ThreadRepository
from rag_qa.modules.chat_threads.schema import ThreadDetail, ThreadListItem


class ThreadService:
    def __init__(
        self, repository: ThreadRepository, qa_graph: CompiledStateGraph, redis: Redis
    ) -> None:
        self.repository = repository
        self.qa_graph = qa_graph
        self.redis = redis

    async def create_or_reuse_thread(self) -> None:
        raise NotImplementedError

    async def list_threads(self, pagination: Pagination) -> PageResult[ThreadListItem]:
        raise NotImplementedError

    async def get_thread(self, thread_id: str) -> ThreadDetail:
        raise NotImplementedError

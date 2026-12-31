from langgraph.graph.state import CompiledStateGraph
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from taskiq import Context, TaskiqDepends

from rag_qa.infra.database import get_session
from rag_qa.infra.redis_client import redis_client
from rag_qa.modules.chat_threads.repository import ThreadRepository


class StreamAnswerTask:
    def __init__(
        self, graph: CompiledStateGraph, redis: Redis, repository: ThreadRepository
    ) -> None:
        self.graph = graph
        self.redis = redis
        self.repository = repository

    async def run(self, thread_id: str, question: str) -> None:
        pass


def get_stream_answer_task(
    context: Context = TaskiqDepends(),
    session: AsyncSession = TaskiqDepends(get_session),
) -> StreamAnswerTask:
    return StreamAnswerTask(context.state.qa_graph, redis_client, ThreadRepository(session))


async def stream_answer(
    thread_id: str,
    question: str,
    task: StreamAnswerTask = TaskiqDepends(get_stream_answer_task),
) -> None:
    await task.run(thread_id, question)

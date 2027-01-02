import json
from typing import Any, cast
from uuid import UUID

from langchain_core.messages import AIMessageChunk, HumanMessage
from langgraph.graph import MessagesState
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import MessagesStreamPart
from pydantic import JsonValue
from sqlalchemy.ext.asyncio import AsyncSession
from taskiq import Context, TaskiqDepends

from rag_qa.common.dto import ThreadEvent
from rag_qa.common.enums import ThreadEventType
from rag_qa.common.thread_event_stream import ThreadEventStream, thread_event_stream
from rag_qa.infra.database import get_session
from rag_qa.modules.chat_threads.enums import ThreadStatus
from rag_qa.modules.chat_threads.repository import ThreadRepository
from rag_qa.modules.materials.repository import MaterialRepository


class StreamAnswerTask:
    def __init__(
        self,
        graph: CompiledStateGraph[MessagesState, None, MessagesState, MessagesState],
        events: ThreadEventStream,
        session: AsyncSession,
    ) -> None:
        self.graph = graph
        self.events: ThreadEventStream = events
        self.session: AsyncSession = session
        self.material_repository: MaterialRepository = MaterialRepository(session)
        self.thread_repository: ThreadRepository = ThreadRepository(session)

    async def run(self, thread_id: str, question: str) -> None:
        [start] = await self.events.read_history(thread_id, count=1)
        run_id = start.run_id
        try:
            async with self.session.begin():
                materials = await self.material_repository.list_material_summaries()

            question_message = HumanMessage(content=question, id=str(run_id))
            material_message = HumanMessage(
                content=f"本轮资料清单\n{json.dumps(materials, ensure_ascii=False)}",
                name="material_catalog",
                id=f"{run_id}:materials",
            )
            call_ids: dict[int, str] = {}
            async for part in self.graph.astream(
                {"messages": [question_message, material_message]},
                config={"configurable": {"thread_id": thread_id}},
                stream_mode="messages",
                version="v2",
            ):
                message, _metadata = cast(MessagesStreamPart, part)["data"]
                if not isinstance(message, AIMessageChunk):
                    continue
                event = self._chunk_event(message, call_ids)
                if event is not None:
                    _ = await self.events.append(thread_id, run_id, event)

            _ = await self.events.append(thread_id, run_id, ThreadEvent(ThreadEventType.DONE, {}))
        except Exception as exc:
            failed = ThreadEvent(
                ThreadEventType.FAILED, {"code": "answer_generation_failed", "message": str(exc)}
            )
            _ = await self.events.append(thread_id, run_id, failed)
            raise
        finally:
            async with self.session.begin():
                thread = await self.thread_repository.get_by_id(UUID(thread_id))
                assert thread is not None
                thread.status = ThreadStatus.IDLE

    def _chunk_event(
        self, chunk: AIMessageChunk, call_ids: dict[int, str]
    ) -> ThreadEvent | None:
        if not chunk.content:
            return None

        block = cast(dict[str, Any], chunk.content[0])
        match block["type"]:
            case ThreadEventType.REASONING:
                data = {key: block[key] for key in ("summary", "content") if block.get(key)}
                if data:
                    return ThreadEvent(ThreadEventType.REASONING, data)
            case ThreadEventType.TEXT:
                if text := block.get("text"):
                    return ThreadEvent(ThreadEventType.TEXT, {"text": text})
            case ThreadEventType.FUNCTION_CALL:
                index = block["index"]
                if "call_id" in block:
                    call_ids[index] = block["call_id"]

                call_data: dict[str, JsonValue] = {"call_id": call_ids[index]}
                for key in ("name", "arguments"):
                    if key in block:
                        call_data[key] = block[key]
                return ThreadEvent(ThreadEventType.FUNCTION_CALL, call_data)
        return None


def get_stream_answer_task(
    context: Context = TaskiqDepends(),
    session: AsyncSession = TaskiqDepends(get_session),
) -> StreamAnswerTask:
    return StreamAnswerTask(context.state.qa_graph, thread_event_stream, session)


async def stream_answer(
    thread_id: str,
    question: str,
    task: StreamAnswerTask = TaskiqDepends(get_stream_answer_task),
) -> None:
    await task.run(thread_id, question)

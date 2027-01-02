from typing import cast
from uuid import UUID

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.common.dto import Page
from rag_qa.common.enums import ThreadEventType
from rag_qa.common.thread_event_stream import ThreadEventStream
from rag_qa.core.exceptions import AppError
from rag_qa.modules.chat_threads.dto import HistoryMessage, MessageContent, ThreadHistory
from rag_qa.modules.chat_threads.enums import MessageRole, ThreadStatus
from rag_qa.modules.chat_threads.models import Thread
from rag_qa.modules.chat_threads.repository import ThreadRepository


_DISPLAY_FIELDS = {
    "reasoning": ("type", "summary", "content"),
    "function_call": ("type", "name", "arguments"),
    "text": ("type", "text"),
}


def _assistant_content(content: MessageContent) -> MessageContent:
    if isinstance(content, str):
        return content

    blocks: MessageContent = []
    for block in content:
        if isinstance(block, str):
            blocks.append(block)
        elif fields := _DISPLAY_FIELDS.get(block.get("type", "")):
            blocks.append({key: block[key] for key in fields if key in block})
    return blocks


class ThreadService:
    def __init__(
        self, session: AsyncSession, qa_graph: CompiledStateGraph, events: ThreadEventStream
    ) -> None:
        self.session = session
        self.repository = ThreadRepository(session)
        self.qa_graph = qa_graph
        self.events = events

    async def create_or_reuse_thread(self) -> UUID:
        async with self.session.begin():
            thread = await self.repository.create_or_reuse_blank()
        return thread.id

    async def list_threads(self, page: int, page_size: int) -> Page[Thread]:
        async with self.session.begin():
            threads, total = await self.repository.list_threads((page - 1) * page_size, page_size)
        return Page(items=threads, total=total, page=page, page_size=page_size)

    async def get_thread(self, thread_id: UUID) -> ThreadHistory:
        async with self.session.begin():
            thread = await self.repository.get_by_id(thread_id)
            if thread is None:
                raise AppError("thread_not_found", "会话不存在", status_code=404)
            status = ThreadStatus(value=thread.status)

        thread_id_str = str(thread_id)
        snapshot = await self.qa_graph.aget_state({"configurable": {"thread_id": thread_id_str}})
        messages = cast(list[BaseMessage], snapshot.values.get("messages", []))
        if status == ThreadStatus.RUNNING:
            messages = await self._messages_through_question(thread_id_str, messages)
        return ThreadHistory(status=status, messages=self._display_messages(messages))

    async def _messages_through_question(
        self, thread_id: str, messages: list[BaseMessage]
    ) -> list[BaseMessage]:
        page = await self.events.read_history(thread_id)
        if not page:
            return messages

        run_id = str(page[0].run_id)
        for index in range(len(messages) - 1, -1, -1):
            message = messages[index]
            if isinstance(message, HumanMessage) and message.id == run_id:
                return messages[: index + 1]

        while page:
            for record in page:
                if record.event.event != ThreadEventType.START:
                    continue
                question = HumanMessage(id=run_id, content=cast(str, record.event.data["content"]))
                return [*messages, question]
            page = await self.events.read_history(thread_id, before_id=page[-1].record_id)
        return messages

    @staticmethod
    def _display_messages(messages: list[BaseMessage]) -> list[HistoryMessage]:
        history: list[HistoryMessage] = []
        for message in messages:
            if isinstance(message, HumanMessage) and message.name != "material_catalog":
                history.append(HistoryMessage(MessageRole.USER, message.content))
            elif isinstance(message, AIMessage):
                history.append(HistoryMessage(MessageRole.ASSISTANT, _assistant_content(message.content)))
        return history

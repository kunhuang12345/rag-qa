from collections.abc import AsyncIterator
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.background_jobs.manager import BackgroundQueueManager
from rag_qa.background_jobs.qa.constants import QueueConstants, TaskConstants
from rag_qa.common.dto import ThreadEvent, ThreadEventRecord
from rag_qa.common.enums import ThreadEventType
from rag_qa.common.thread_event_stream import ThreadEventStream
from rag_qa.core.exceptions import AppError
from rag_qa.modules.chat_threads.enums import ThreadStatus
from rag_qa.modules.chat_threads.repository import ThreadRepository


class ChatService:
    def __init__(
        self,
        session: AsyncSession,
        events: ThreadEventStream,
        queues: BackgroundQueueManager,
    ) -> None:
        self.session = session
        self.repository = ThreadRepository(session)
        self.events = events
        self.queues = queues

    async def submit_question(self, thread_id: UUID, question: str) -> None:
        async with self.session.begin():
            thread = await self.repository.get_by_id(thread_id)
            if thread is None:
                raise AppError("thread_not_found", "会话不存在", status_code=404)

            thread.status = ThreadStatus.RUNNING
            if not thread.title:
                thread.title = question[:30]

        thread_id_str = str(thread_id)
        run_id = uuid4()
        _ = await self.events.append(
            thread_id_str,
            run_id,
            ThreadEvent(event=ThreadEventType.START, data={"content": question}),
        )
        _ = await self.queues.enqueue(
            QueueConstants.NAME,
            TaskConstants.STREAM_ANSWER,
            thread_id=thread_id_str,
            question=question,
        )

    async def stream_thread_events(self, thread_id: UUID) -> AsyncIterator[ThreadEvent]:
        async with self.session.begin():
            if await self.repository.get_by_id(thread_id) is None:
                raise AppError("thread_not_found", "会话不存在", status_code=404)

        return self._stream_run_events(str(thread_id))

    async def _stream_run_events(self, thread_id: str) -> AsyncIterator[ThreadEvent]:
        async for record in self._iter_run_records(thread_id):
            event = record.event
            if event.event == ThreadEventType.START:
                continue
            yield event
            if event.event in (ThreadEventType.DONE, ThreadEventType.FAILED):
                return

    async def _iter_run_records(self, thread_id: str) -> AsyncIterator[ThreadEventRecord]:
        page = await self.events.read_history(thread_id)
        if not page:
            return

        cursor = page[0].record_id
        history: list[ThreadEventRecord] = []
        while page:
            for record in page:
                history.append(record)
                if record.event.event == ThreadEventType.START:
                    break
            else:
                page = await self.events.read_history(thread_id, before_id=page[-1].record_id)
                continue
            break

        for record in reversed(history):
            yield record

        while True:
            records = await self.events.read_after(thread_id, cursor)
            for record in records:
                cursor = record.record_id
                yield record

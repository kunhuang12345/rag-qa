from typing import Self

from pydantic import BaseModel

from rag_qa.common.schema import BaseSchema
from rag_qa.modules.chat_threads.dto import MessageContent, ThreadHistory
from rag_qa.modules.chat_threads.enums import MessageRole, ThreadStatus
from rag_qa.modules.chat_threads.models import Thread


class ThreadCreateResponse(BaseModel):
    thread_id: str


class ThreadListItem(BaseSchema):
    id: str
    session_name: str

    @classmethod
    def from_thread(cls, thread: Thread) -> Self:
        return cls(id=str(thread.id), session_name=thread.title or "新会话")


class ThreadMessage(BaseModel):
    role: MessageRole
    content: MessageContent


class ThreadDetail(BaseModel):
    status: ThreadStatus
    messages: list[ThreadMessage]

    @classmethod
    def from_history(cls, history: ThreadHistory) -> Self:
        return cls(
            status=history.status,
            messages=[ThreadMessage(role=m.role, content=m.content) for m in history.messages],
        )

from pydantic import BaseModel

from rag_qa.common.schema import BaseSchema
from rag_qa.modules.chat_threads.enums import MessageRole, ThreadStatus


class ThreadListItem(BaseSchema):
    id: str
    session_name: str


class ThreadMessage(BaseModel):
    role: MessageRole
    content: str


class ThreadDetail(BaseModel):
    status: ThreadStatus
    messages: list[ThreadMessage]

from dataclasses import dataclass

from rag_qa.modules.chat_threads.enums import MessageRole, ThreadStatus


@dataclass(frozen=True)
class HistoryMessage:
    role: MessageRole
    content: str


@dataclass(frozen=True)
class ThreadHistory:
    status: ThreadStatus
    messages: list[HistoryMessage]

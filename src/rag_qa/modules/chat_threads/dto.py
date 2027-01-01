from dataclasses import dataclass
from typing import Any

from rag_qa.modules.chat_threads.enums import MessageRole, ThreadStatus


type MessageContent = str | list[str | dict[str, Any]]


@dataclass(frozen=True)
class HistoryMessage:
    role: MessageRole
    content: MessageContent


@dataclass(frozen=True)
class ThreadHistory:
    status: ThreadStatus
    messages: list[HistoryMessage]

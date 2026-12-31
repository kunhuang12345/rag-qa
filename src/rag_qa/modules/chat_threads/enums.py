from enum import StrEnum


class ThreadStatus(StrEnum):
    IDLE = "idle"
    RUNNING = "running"


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"

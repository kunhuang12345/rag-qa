from enum import StrEnum


# 标记会话是否正在生成回答。
class ThreadStatus(StrEnum):
    IDLE = "idle"
    RUNNING = "running"


# 标记会话消息的发送方。
class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"

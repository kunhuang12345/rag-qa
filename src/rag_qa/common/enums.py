from enum import StrEnum


# 标识一轮问答写入 Redis Stream 的事件类型。
class ThreadEventType(StrEnum):
    START = "start"
    REASONING = "reasoning"
    TEXT = "text"
    FUNCTION_CALL = "function_call"
    DONE = "done"
    FAILED = "failed"

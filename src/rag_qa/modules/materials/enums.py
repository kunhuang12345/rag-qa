from enum import StrEnum


# 标记资料的入库进度和处理结果。
class MaterialStatus(StrEnum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"

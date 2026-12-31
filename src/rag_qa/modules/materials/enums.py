from enum import StrEnum


class MaterialStatus(StrEnum):
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"

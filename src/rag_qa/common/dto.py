from dataclasses import dataclass
from uuid import UUID

from pydantic import JsonValue

from rag_qa.common.enums import ThreadEventType


@dataclass(frozen=True)
class Page[T]:
    items: list[T]
    total: int
    page: int
    page_size: int


@dataclass(frozen=True)
class ThreadEvent:
    event: ThreadEventType
    data: dict[str, JsonValue]


@dataclass(frozen=True)
class ThreadEventRecord:
    record_id: str
    run_id: UUID
    event: ThreadEvent

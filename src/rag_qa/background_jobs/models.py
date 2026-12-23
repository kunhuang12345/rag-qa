from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rag_qa.background_jobs.producer import BaseTaskProducer


@dataclass(frozen=True, slots=True)
class WorkerSpec:
    name: str
    broker_path: str
    cli_args: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class BackgroundQueueDefinition:
    queue_name: str
    create_producer: Callable[[], "BaseTaskProducer"]

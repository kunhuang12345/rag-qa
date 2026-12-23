from collections.abc import Mapping
from typing import Any

from taskiq import AsyncTaskiqTask

from rag_qa.background_jobs.models import BackgroundQueueDefinition
from rag_qa.background_jobs.producer import BaseTaskProducer
from rag_qa.background_jobs.registry import get_queue_definitions


class BackgroundQueueManager:
    def __init__(self) -> None:
        self._definitions: dict[str, BackgroundQueueDefinition] = {}
        self._producers: dict[str, BaseTaskProducer] = {}

    def register(self, definition: BackgroundQueueDefinition) -> None:
        if definition.queue_name in self._definitions:
            raise ValueError(
                f"Background queue already registered: {definition.queue_name}"
            )
        self._definitions[definition.queue_name] = definition

    async def setup(self) -> None:
        for definition in self._definitions.values():
            producer = definition.create_producer()
            self._producers[definition.queue_name] = producer
            await producer.startup()

    async def teardown(self) -> None:
        for producer in self._producers.values():
            await producer.shutdown()
        self._producers.clear()
        self._definitions.clear()

    def producer(self, queue_name: str) -> BaseTaskProducer:
        if queue_name not in self._producers:
            raise Exception(f"No producer for background queue: {queue_name}")
        return self._producers[queue_name]

    async def enqueue(
        self,
        queue_name: str,
        task_name: str,
        *args: object,
        labels: Mapping[str, object] | None = None,
        **kwargs: object,
    ) -> AsyncTaskiqTask[Any]:
        return await self.producer(queue_name).enqueue(
            task_name,
            *args,
            labels=labels,
            **kwargs,
        )


_queue_manager = BackgroundQueueManager()


async def init_background_queues() -> BackgroundQueueManager:
    for definition in get_queue_definitions():
        _queue_manager.register(definition)
    await _queue_manager.setup()
    return _queue_manager


async def close_background_queues() -> None:
    await _queue_manager.teardown()


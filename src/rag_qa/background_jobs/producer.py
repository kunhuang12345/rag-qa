from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, override

from structlog.stdlib import BoundLogger
from taskiq import AsyncBroker, AsyncTaskiqTask
from taskiq.kicker import AsyncKicker

from rag_qa.core.logging import get_logger


class BaseTaskProducer(ABC):
    @property
    @abstractmethod
    def queue_name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    async def startup(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def shutdown(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def enqueue(
        self,
        task_name: str,
        *args: object,
        labels: Mapping[str, object] | None = None,
        **kwargs: object,
    ) -> AsyncTaskiqTask[Any]:
        raise NotImplementedError


class TaskiqProducer(BaseTaskProducer):
    def __init__(self, queue_name: str, broker: AsyncBroker) -> None:
        self._queue_name: str = queue_name
        self._broker: AsyncBroker = broker
        self._logger: BoundLogger = get_logger(__name__)

    @property
    @override
    def queue_name(self) -> str:
        return self._queue_name

    @override
    async def startup(self) -> None:
        await self._broker.startup()
        self._logger.info(
            "Taskiq producer broker 已启动",
            queue_name=self._queue_name,
        )

    @override
    async def shutdown(self) -> None:
        await self._broker.shutdown()
        self._logger.info(
            "Taskiq producer broker 已关闭",
            queue_name=self._queue_name,
        )

    @override
    async def enqueue(
        self,
        task_name: str,
        *args: object,
        labels: Mapping[str, object] | None = None,
        **kwargs: object,
    ) -> AsyncTaskiqTask[Any]:
        kicker = AsyncKicker(
            task_name=task_name,
            broker=self._broker,
            labels=dict(labels or {}),
        )
        return await kicker.kiq(*args, **kwargs)

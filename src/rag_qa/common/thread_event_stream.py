import json
from typing import cast
from uuid import UUID

from pydantic import JsonValue
from redis.asyncio import Redis

from rag_qa.common.dto import ThreadEvent, ThreadEventRecord
from rag_qa.common.enums import ThreadEventType
from rag_qa.infra.redis_client import redis_client


# 项目 Redis 客户端启用 decode_responses，Stream ID 和字段均为字符串。
type StreamEntries = list[tuple[str, dict[str, str]]]


class ThreadEventStream:
    def __init__(self, redis: Redis) -> None:
        self.redis: Redis = redis

    @staticmethod
    def _key(thread_id: str) -> str:
        return f"rag-qa:thread:{thread_id}:events"

    @staticmethod
    def _decode(record_id: str, fields: dict[str, str]) -> ThreadEventRecord:
        return ThreadEventRecord(
            record_id=record_id,
            run_id=UUID(fields["run_id"]),
            event=ThreadEvent(
                event=ThreadEventType(fields["event"]),
                data=cast(dict[str, JsonValue], json.loads(fields["data"])),
            ),
        )

    async def append(self, thread_id: str, run_id: UUID, event: ThreadEvent) -> str:
        record_id = await self.redis.xadd(
            self._key(thread_id),
            {
                "run_id": str(run_id),
                "event": event.event.value,
                "data": json.dumps(event.data, ensure_ascii=False),
            },
        )
        return cast(str, record_id)

    async def read_history(
        self, thread_id: str, *, before_id: str | None = None, count: int = 100
    ) -> list[ThreadEventRecord]:
        """从新到旧读取一页，不包含 before_id 对应的记录。"""
        upper_bound = "+" if before_id is None else f"({before_id}"
        entries = cast(
            StreamEntries,
            await self.redis.xrevrange(self._key(thread_id), max=upper_bound, count=count),
        )
        return [self._decode(record_id, fields) for record_id, fields in entries]

    async def read_after(
        self, thread_id: str, after_id: str, *, count: int = 100
    ) -> list[ThreadEventRecord]:
        """等待游标之后的记录，按写入顺序返回一批。"""
        streams = cast(
            list[tuple[str, StreamEntries]],
            await self.redis.xread({self._key(thread_id): after_id}, count=count, block=60_000),
        )
        return [
            self._decode(record_id, fields)
            for _, entries in streams
            for record_id, fields in entries
        ]


thread_event_stream = ThreadEventStream(redis_client)

from typing import Any

from taskiq import TaskiqMessage, TaskiqMiddleware, TaskiqResult

from rag_qa.core.logging import get_logger

logger = get_logger(__name__)


class TaskErrorMiddleware(TaskiqMiddleware):
    def on_error(
        self,
        message: TaskiqMessage,
        result: TaskiqResult[Any],
        exception: BaseException,
    ) -> None:
        logger.error(
            "后台任务执行失败",
            task_name=message.task_name,
            task_id=message.task_id,
            error_type=type(exception).__name__,
            error=str(exception),
        )

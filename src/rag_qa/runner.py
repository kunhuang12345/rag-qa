import asyncio
import logging
import os
import subprocess
import sys
import threading
from contextlib import AsyncExitStack
from pathlib import Path
from pkgutil import resolve_name
from typing import cast

from taskiq import AsyncBroker
from taskiq.api import run_receiver_task

from rag_qa.background_jobs.registry import get_worker_specs

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
TASKIQ = [sys.executable, "-m", "taskiq"]


def monitor_process(process_name: str, process: subprocess.Popen[str]) -> None:
    assert process.stdout is not None

    logger = logging.getLogger("taskiq.output")
    logger.setLevel(logging.INFO)
    for output in process.stdout:
        logger.info("%s: %s", process_name, output.rstrip("\r\n"))


def run_jobs() -> None:
    all_workers = [
        (
            worker.name,
            [*TASKIQ, "worker", worker.broker_path, *worker.cli_args],
        )
        for worker in get_worker_specs()
    ]

    source_dir = PROJECT_ROOT / "src"
    inherited_pythonpath = os.environ.get("PYTHONPATH")
    worker_env = {
        **os.environ,
        "PYTHONPATH": (
            f"{source_dir}{os.pathsep}{inherited_pythonpath}"
            if inherited_pythonpath
            else str(source_dir)
        ),
    }

    processes = []
    for name, command in all_workers:
        process = subprocess.Popen(
            command,
            cwd=PROJECT_ROOT,
            env=worker_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        processes.append((name, process))

    threads = []
    for name, process in processes:
        thread = threading.Thread(target=monitor_process, args=(name, process))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()


async def run_windows_workers() -> None:
    async with AsyncExitStack() as brokers, asyncio.TaskGroup() as receivers:
        for spec in get_worker_specs():
            broker = cast(AsyncBroker, resolve_name(spec.broker_path))
            broker.is_worker_process = True
            _ = brokers.push_async_callback(broker.shutdown)
            await broker.startup()
            _ = receivers.create_task(run_receiver_task(broker), name=spec.name)


def main() -> None:
    from rag_qa.core.config import settings
    from rag_qa.core.logging import configure_logging

    configure_logging(settings.logging.level, process="jobs")
    if sys.platform == "win32":
        asyncio.run(run_windows_workers(), loop_factory=asyncio.SelectorEventLoop)
    else:
        run_jobs()


if __name__ == "__main__":
    main()

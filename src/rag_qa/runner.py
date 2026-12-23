import os
import subprocess
import sys
import threading
from pathlib import Path

from rag_qa.background_jobs.registry import get_worker_specs

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
TASKIQ = [sys.executable, "-m", "taskiq"]


def monitor_process(process_name: str, process: subprocess.Popen[str]) -> None:
    assert process.stdout is not None

    while True:
        output = process.stdout.readline()

        if output:
            print(f"{process_name}: {output.strip()}", flush=True)

        if process.poll() is not None:
            break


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


def main() -> None:
    run_jobs()


if __name__ == "__main__":
    main()

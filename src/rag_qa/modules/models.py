from importlib import import_module
from pathlib import Path


def load_models() -> None:
    """导入业务和分块模型，将 PostgreSQL 表注册到 Base.metadata。"""
    modules_dir = Path(__file__).resolve().parent
    for path in sorted(modules_dir.glob("*/models.py")):
        _ = import_module(f"rag_qa.modules.{path.parent.name}.models")
    _ = import_module("rag_qa.rag.models")

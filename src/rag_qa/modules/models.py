from importlib import import_module
from pathlib import Path


def load_models() -> None:
    """导入各业务 models 包中的模型，使业务表注册到 Base.metadata。"""
    modules_dir = Path(__file__).resolve().parent
    for path in sorted(modules_dir.rglob("models/*.py")):
        if path.name == "__init__.py":
            continue
        module_path = path.relative_to(modules_dir).with_suffix("")
        _ = import_module("rag_qa.modules." + ".".join(module_path.parts))

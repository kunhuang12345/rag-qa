from importlib.resources import files


def _read_prompt(filename: str) -> str:
    return (files(__package__) / filename).read_text(encoding="utf-8")


MARKDOWN_RESTORE_PROMPT = _read_prompt("markdown_restore.md")
QA_SYSTEM_PROMPT = _read_prompt("qa.md")

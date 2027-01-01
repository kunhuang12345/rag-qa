from typing import TypedDict

from rag_qa.modules.materials.dto import QAMaterial


class QAContext(TypedDict):
    materials: list[QAMaterial]

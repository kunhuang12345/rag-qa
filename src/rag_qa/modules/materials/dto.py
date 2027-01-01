from dataclasses import dataclass
from typing import TypedDict


class QAMaterial(TypedDict):
    material_name: str
    desc: str | None
    status: str


@dataclass(frozen=True)
class UploadTarget:
    upload_url: str
    object_key: str

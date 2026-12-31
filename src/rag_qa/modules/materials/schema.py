from typing import Self
from uuid import UUID

from pydantic import BaseModel, Field

from rag_qa.common.schema import BaseSchema
from rag_qa.modules.materials.dto import UploadTarget
from rag_qa.modules.materials.enums import MaterialStatus


class MaterialUploadRequest(BaseModel):
    original_file_name: str = Field(min_length=1)


class MaterialUploadResponse(BaseModel):
    upload_url: str
    object_key: str

    @classmethod
    def from_target(cls, target: UploadTarget) -> Self:
        return cls(upload_url=target.upload_url, object_key=target.object_key)


class MaterialUploadConfirmRequest(BaseModel):
    object_key: str
    material_name: str = Field(min_length=1)
    desc: str | None = None


class MaterialListItem(BaseSchema):
    id: UUID
    material_name: str
    desc: str | None
    status: MaterialStatus

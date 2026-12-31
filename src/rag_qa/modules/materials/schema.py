from uuid import UUID

from pydantic import BaseModel, Field

from rag_qa.common.schema import BaseSchema
from rag_qa.modules.materials.enums import MaterialStatus


class MaterialUploadRequest(BaseModel):
    original_file_name: str = Field(min_length=1)


class MaterialUploadResponse(BaseModel):
    upload_url: str
    object_key: str


class MaterialUploadConfirmRequest(BaseModel):
    object_key: str
    material_name: str = Field(min_length=1)
    desc: str | None = None


class MaterialListItem(BaseSchema):
    id: UUID
    material_name: str
    desc: str | None
    status: MaterialStatus

from uuid import UUID

from sqlalchemy import ForeignKey, Text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from rag_qa.common.models import Base, CreatedAtMixin, UpdatedAtMixin


class ParentChunk(Base, CreatedAtMixin, UpdatedAtMixin):
    __tablename__: str = "parent_chunks"

    material_id: Mapped[UUID] = mapped_column(ForeignKey("materials.id"))
    section_path: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    content: Mapped[str] = mapped_column(Text)

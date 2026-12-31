from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from rag_qa.common.models import Base, CreatedAtMixin, UpdatedAtMixin


class Material(Base, CreatedAtMixin, UpdatedAtMixin):
    __tablename__: str = "materials"

    material_name: Mapped[str] = mapped_column(Text, unique=True)
    desc: Mapped[str | None] = mapped_column(Text)
    object_key: Mapped[str] = mapped_column(Text, unique=True)
    status: Mapped[str] = mapped_column(Text)
    error_message: Mapped[str | None] = mapped_column(Text)

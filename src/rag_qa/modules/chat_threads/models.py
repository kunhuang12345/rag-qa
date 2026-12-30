from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from rag_qa.common.models import Base, CreatedAtMixin, UpdatedAtMixin


class Thread(Base, CreatedAtMixin, UpdatedAtMixin):
    __tablename__: str = "chat_threads"

    title: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default="idle")

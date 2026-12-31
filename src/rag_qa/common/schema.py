from collections.abc import Callable
from typing import Generic, Self, TypeVar

from pydantic import BaseModel, ConfigDict, Field

from rag_qa.common.dto import Page

T = TypeVar("T")


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Pagination(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PageResult(BaseSchema, Generic[T]):
    items: list[T]
    total: int = Field(ge=0)
    page: int
    page_size: int

    @classmethod
    def from_page[Item](cls, page: Page[Item], map_item: Callable[[Item], T]) -> Self:
        return cls(
            items=[map_item(item) for item in page.items],
            total=page.total,
            page=page.page,
            page_size=page.page_size,
        )

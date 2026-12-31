from abc import ABC, abstractmethod
from typing import override

from langchain_core.documents import Document
from pydantic import BaseModel, SecretStr


class BaseReranker(BaseModel, ABC):
    @abstractmethod
    def rerank(self, query: str, documents: list[Document]) -> list[Document]:
        ...

    @abstractmethod
    async def arerank(self, query: str, documents: list[Document]) -> list[Document]:
        ...


class SiliconFlowRerank(BaseReranker):
    model: str
    base_url: str
    api_key: SecretStr
    top_n: int = 5
    return_documents: bool = False
    max_chunks_per_doc: int = 1024
    overlap_tokens: int = 80

    @override
    def rerank(self, query: str, documents: list[Document]) -> list[Document]:
        raise NotImplementedError

    @override
    async def arerank(self, query: str, documents: list[Document]) -> list[Document]:
        raise NotImplementedError

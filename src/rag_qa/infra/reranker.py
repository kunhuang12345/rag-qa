from abc import ABC, abstractmethod
from typing import override

import httpx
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

    def _payload(self, query: str, documents: list[Document]) -> dict[str, object]:
        return {
            "model": self.model,
            "query": query,
            "documents": [doc.page_content for doc in documents],
            "top_n": min(self.top_n, len(documents)),
            "return_documents": self.return_documents,
            "max_chunks_per_doc": self.max_chunks_per_doc,
            "overlap_tokens": self.overlap_tokens,
        }

    def _ranked_documents(self, response: httpx.Response, documents: list[Document]) -> list[Document]:
        _ = response.raise_for_status()
        results = sorted(response.json()["results"], key=lambda item: item["relevance_score"], reverse=True)
        return [documents[item["index"]] for item in results[: self.top_n]]

    @override
    def rerank(self, query: str, documents: list[Document]) -> list[Document]:
        if not documents:
            return []
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                self.base_url,
                headers={"Authorization": f"Bearer {self.api_key.get_secret_value()}"},
                json=self._payload(query, documents),
            )
        return self._ranked_documents(response, documents)

    @override
    async def arerank(self, query: str, documents: list[Document]) -> list[Document]:
        if not documents:
            return []
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.base_url,
                headers={"Authorization": f"Bearer {self.api_key.get_secret_value()}"},
                json=self._payload(query, documents),
            )
        return self._ranked_documents(response, documents)

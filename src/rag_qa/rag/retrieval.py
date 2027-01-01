from typing import TypedDict
from uuid import UUID

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from sqlalchemy import Uuid, cast, func, select
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from rag_qa.infra.database import AsyncSessionFactory
from rag_qa.infra.model_clients import embeddings, reranker
from rag_qa.infra.reranker import BaseReranker
from rag_qa.modules.materials.models import Material
from rag_qa.rag.models import ParentChunk
from rag_qa.rag.qa_vector_store import QAVectorStore, qa_vector_store


class RetrievalResult(TypedDict):
    content: str
    source: str
    parent_chunk_id: str


class QARetrieval:
    def __init__(
        self,
        vector_store: QAVectorStore,
        session_factory: async_sessionmaker[AsyncSession],
        embeddings: Embeddings,
        reranker: BaseReranker,
    ) -> None:
        self.vector_store = vector_store
        self.session_factory = session_factory
        self.embeddings = embeddings
        self.reranker = reranker

    async def retrieve(
        self,
        query: str | None = None,
        *,
        expand_parent: bool = False,
        parent_chunk_ids: list[str] | None = None,
    ) -> list[RetrievalResult]:
        if expand_parent:
            if not parent_chunk_ids:
                raise ValueError("展开父块时需要提供 parent_chunk_ids")
            parent_ids = list(dict.fromkeys(UUID(value) for value in parent_chunk_ids))
            return await self._expand_parents(parent_ids)

        if not query or not query.strip():
            raise ValueError("检索子块时需要提供 query")

        vector = await self.embeddings.aembed_query(query)
        candidates = await self.vector_store.hybrid_search(query, vector)
        if not candidates:
            return []

        ranked = await self.reranker.arerank(query, candidates)
        if not ranked:
            return []
        return await self._child_results(ranked)

    async def _child_results(self, ranked: list[Document]) -> list[RetrievalResult]:
        parent_ids = {UUID(doc.metadata["parent_id"]) for doc in ranked}
        statement = (
            select(ParentChunk.id, ParentChunk.section_path, Material.material_name)
            .join(Material, ParentChunk.material_id == Material.id)
            .where(ParentChunk.id.in_(parent_ids))
        )
        async with self.session_factory() as session:
            rows = (await session.execute(statement)).all()

        sources = {str(parent_id): (name, path) for parent_id, path, name in rows}
        results: list[RetrievalResult] = []
        for doc in ranked:
            parent_id = doc.metadata["parent_id"]
            if parent_id in sources:
                name, path = sources[parent_id]
                results.append(self._format_result(parent_id, name, path, doc.page_content))
        return results

    async def _expand_parents(self, parent_ids: list[UUID]) -> list[RetrievalResult]:
        statement = (
            select(ParentChunk, Material.material_name)
            .join(Material, ParentChunk.material_id == Material.id)
            .where(ParentChunk.id.in_(parent_ids))
            .order_by(func.array_position(cast(parent_ids, ARRAY(Uuid)), ParentChunk.id))
        )
        async with self.session_factory() as session:
            rows = (await session.execute(statement)).all()

        return [
            self._format_result(str(parent.id), name, parent.section_path, parent.content)
            for parent, name in rows
        ]

    @staticmethod
    def _format_result(
        parent_id: str, name: str, section_path: list[str], text: str
    ) -> RetrievalResult:
        return {
            "content": "\n".join([*section_path, text]),
            "source": " / ".join([name, *section_path]),
            "parent_chunk_id": parent_id,
        }


qa_retrieval = QARetrieval(qa_vector_store, AsyncSessionFactory, embeddings, reranker)

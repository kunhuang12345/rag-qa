from typing import TypedDict

from langchain_core.embeddings import Embeddings
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from rag_qa.infra.database import AsyncSessionFactory
from rag_qa.infra.model_clients import embeddings, reranker
from rag_qa.infra.reranker import BaseReranker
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
        pass


qa_retrieval = QARetrieval(qa_vector_store, AsyncSessionFactory, embeddings, reranker)

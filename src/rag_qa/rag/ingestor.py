from typing import BinaryIO
from uuid import UUID

from langchain_core.embeddings import Embeddings
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from rag_qa.infra.database import AsyncSessionFactory
from rag_qa.infra.model_clients import chunking_embeddings, embeddings
from rag_qa.rag.qa_vector_store import QAVectorStore, qa_vector_store


class QAIngestor:
    def __init__(
        self,
        vector_store: QAVectorStore,
        session_factory: async_sessionmaker[AsyncSession],
        embeddings: Embeddings,
        chunking_embeddings: Embeddings,
    ) -> None:
        self.vector_store = vector_store
        self.session_factory = session_factory
        self.embeddings = embeddings
        self.chunking_embeddings = chunking_embeddings

    async def ingest(self, material_id: UUID, file_ext: str, file: BinaryIO) -> None:
        pass


qa_ingestor = QAIngestor(qa_vector_store, AsyncSessionFactory, embeddings, chunking_embeddings)

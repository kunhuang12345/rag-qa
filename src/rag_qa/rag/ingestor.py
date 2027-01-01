import asyncio
from itertools import batched
from typing import BinaryIO
from uuid import UUID

from langchain_core.embeddings.embeddings import Embeddings
from sqlalchemy import delete
from sqlalchemy.ext.asyncio.session import AsyncSession, async_sessionmaker

from rag_qa.infra.database import AsyncSessionFactory
from rag_qa.infra.model_clients import (
    chunking_embeddings,
    embeddings,
    ingest_ocr_model,
    markdown_restore_model,
)
from rag_qa.modules.materials.enums import MaterialStatus
from rag_qa.modules.materials.repository import MaterialRepository
from rag_qa.rag.markdown_processor import MarkdownProcessor
from rag_qa.rag.material_chunker import MaterialChunker
from rag_qa.rag.models import ParentChunk
from rag_qa.rag.qa_vector_store import QAVectorStore, qa_vector_store


class QAIngestor:
    def __init__(
        self,
        markdown_processor: MarkdownProcessor,
        chunker: MaterialChunker,
        embeddings: Embeddings,
        vector_store: QAVectorStore,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self.markdown_processor: MarkdownProcessor = markdown_processor
        self.chunker: MaterialChunker = chunker
        self.embeddings: Embeddings = embeddings
        self.vector_store: QAVectorStore = vector_store
        self.session_factory: async_sessionmaker[AsyncSession] = session_factory

    async def ingest(self, material_id: UUID, file_ext: str, file: BinaryIO) -> None:
        parent_ids: list[UUID] = []
        try:
            markdown = await self.markdown_processor.process(file_ext, file)
            parents, children = await asyncio.to_thread(self.chunker.split, material_id, markdown)
            if not children:
                raise ValueError("资料中没有可入库的正文")

            vectors = await self.embeddings.aembed_documents(
                [child.page_content for child in children]
            )

            parent_ids = [parent.id for parent in parents]
            async with self.session_factory.begin() as session:
                session.add_all(parents)

            await self.vector_store.insert_children(children, vectors)
            async with self.session_factory.begin() as session:
                await MaterialRepository(session).set_ingest_status(material_id, MaterialStatus.READY)
        except Exception as exc:
            await self._record_failure(material_id, parent_ids, exc)
            raise

    async def _record_failure(
        self, material_id: UUID, parent_ids: list[UUID], error: Exception
    ) -> None:
        async with self.session_factory.begin() as session:
            await MaterialRepository(session).set_ingest_status(
                material_id, MaterialStatus.FAILED, str(error)
            )

        if not parent_ids:
            return
        await self.vector_store.delete_by_parent_ids(parent_ids)
        async with self.session_factory.begin() as session:
            for ids in batched(parent_ids, 512):
                _ = await session.execute(delete(ParentChunk).where(ParentChunk.id.in_(ids)))


qa_ingestor = QAIngestor(
    markdown_processor=MarkdownProcessor(
        ocr_model=ingest_ocr_model,
        structure_model=markdown_restore_model,
    ),
    chunker=MaterialChunker(chunking_embeddings=chunking_embeddings),
    embeddings=embeddings,
    vector_store=qa_vector_store,
    session_factory=AsyncSessionFactory,
)

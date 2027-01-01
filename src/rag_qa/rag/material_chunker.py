from functools import partial
from uuid import UUID, uuid4

from langchain_core.documents.base import Document
from langchain_core.embeddings.embeddings import Embeddings
from langchain_experimental.text_splitter import SemanticChunker
from langchain_text_splitters import (
    ExperimentalMarkdownSyntaxTextSplitter,
    RecursiveCharacterTextSplitter,
)

from rag_qa.rag.models import ParentChunk
from rag_qa.rag.tokenizer import count_tokens


SENTENCE_SPLIT_REGEX = (
    r"\r?\n+"
    r"|(?<=[。！？!?])(?![。！？!?”’」』\"'])[ \t]*(?=\S)"
    r"|(?<=[。！？!?][”’」』\"'])[ \t]*(?=\S)"
    r"|(?<=\.)[ \t]+"
    r"|(?<=\.[”’」』\"'])[ \t]+"
)


class MaterialChunker:
    def __init__(self, chunking_embeddings: Embeddings) -> None:
        self.parent_splitter: RecursiveCharacterTextSplitter = RecursiveCharacterTextSplitter(
            chunk_size=5120,
            chunk_overlap=102,
            separators=["\n\n", "\n"],
            keep_separator="end",
            strip_whitespace=False,
            length_function=partial(count_tokens, model="Qwen/Qwen3-Embedding-4B"),
        )
        self.semantic_splitter: SemanticChunker = SemanticChunker(
            chunking_embeddings,
            buffer_size=1,
            breakpoint_threshold_type="percentile",
            breakpoint_threshold_amount=95,
            sentence_split_regex=SENTENCE_SPLIT_REGEX,
        )

    def split(
        self, material_id: UUID, markdown: str
    ) -> tuple[list[ParentChunk], list[Document]]:
        parents = self._split_parents(material_id, markdown)
        children = self._split_children(parents)
        return parents, children

    def _split_parents(self, material_id: UUID, structured_markdown: str) -> list[ParentChunk]:
        header_splitter = ExperimentalMarkdownSyntaxTextSplitter(strip_headers=True)
        sections: list[Document] = header_splitter.split_text(structured_markdown)
        parents: list[ParentChunk] = []
        for section in sections:
            path = [
                section.metadata[key]
                for level in range(1, 7)
                if (key := f"Header {level}") in section.metadata
            ]
            for text in self.parent_splitter.split_text(section.page_content):
                if text.strip():
                    parents.append(
                        ParentChunk(id=uuid4(), material_id=material_id, section_path=path, content=text)
                    )
        return parents

    def _split_children(self, parents: list[ParentChunk]) -> list[Document]:
        return self.semantic_splitter.create_documents(
            texts=[parent.content for parent in parents],
            metadatas=[{"parent_chunk_id": str(parent.id)} for parent in parents],
        )

import json
from itertools import batched
from uuid import UUID

from langchain_core.documents import Document
from pymilvus import AnnSearchRequest, CollectionSchema, DataType, FieldSchema, Function, FunctionType, RRFRanker
from pymilvus.milvus_client.async_milvus_client import AsyncMilvusClient

from rag_qa.core.config import settings
from rag_qa.infra.milvus import milvus_client


class QAVectorStore:
    collection_name: str = "qa_child_chunks"

    def __init__(self, client: AsyncMilvusClient) -> None:
        self.client: AsyncMilvusClient = client

    async def hybrid_search(self, query: str, query_vector: list[float]) -> list[Document]:
        dense = AnnSearchRequest(
            data=[query_vector], anns_field="dense", param={"metric_type": "COSINE"}, limit=30
        )
        sparse = AnnSearchRequest(
            data=[query], anns_field="sparse", param={"metric_type": "BM25"}, limit=30
        )
        results = await self.client.hybrid_search(
            collection_name=self.collection_name,
            reqs=[dense, sparse],
            ranker=RRFRanker(),
            limit=20,
            output_fields=["page_content", "parent_chunk_id"],
        )
        documents: list[Document] = []
        for hit in results[0]:
            entity = hit["entity"]
            documents.append(
                Document(page_content=entity["page_content"], metadata={"parent_id": entity["parent_chunk_id"]})
            )
        return documents

    async def insert_children(
        self, children: list[Document], vectors: list[list[float]]
    ) -> None:
        for batch in batched(zip(children, vectors, strict=True), 128):
            rows = [
                {
                    "parent_chunk_id": child.metadata["parent_chunk_id"],
                    "page_content": child.page_content,
                    "dense": vector,
                }
                for child, vector in batch
            ]
            await self.client.insert(collection_name=self.collection_name, data=rows)

    async def delete_by_parent_ids(self, parent_ids: list[UUID]) -> None:
        for batch in batched(parent_ids, 128):
            ids = json.dumps([str(parent_id) for parent_id in batch])
            await self.client.delete(
                collection_name=self.collection_name, filter=f"parent_chunk_id in {ids}"
            )


async def init_qa_vector_store() -> None:
    schema = CollectionSchema(
        fields=[
            FieldSchema("id", DataType.INT64, is_primary=True),
            FieldSchema("parent_chunk_id", DataType.VARCHAR, max_length=36),
            FieldSchema(
                "page_content",
                DataType.VARCHAR,
                max_length=65535,
                enable_analyzer=True,
                analyzer_params={"tokenizer": "jieba"},
            ),
            FieldSchema("dense", DataType.FLOAT_VECTOR, dim=settings.embedding.dimension),
            FieldSchema("sparse", DataType.SPARSE_FLOAT_VECTOR),
        ],
        functions=[
            Function(
                name="page_content_bm25",
                function_type=FunctionType.BM25,
                input_field_names=["page_content"],
                output_field_names=["sparse"],
            ),
        ],
        auto_id=True,
    )

    index_params = milvus_client.prepare_index_params()
    index_params.add_index(
        field_name="dense", index_type="AUTOINDEX", metric_type="COSINE"
    )
    index_params.add_index(
        field_name="sparse", index_type="SPARSE_INVERTED_INDEX", metric_type="BM25"
    )
    await milvus_client.create_collection(
        QAVectorStore.collection_name,
        schema=schema,
        index_params=index_params,
    )


qa_vector_store = QAVectorStore(milvus_client)

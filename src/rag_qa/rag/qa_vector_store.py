from pymilvus import CollectionSchema, DataType, FieldSchema, Function, FunctionType
from pymilvus.milvus_client.async_milvus_client import AsyncMilvusClient

from rag_qa.core.config import settings
from rag_qa.infra.milvus import milvus_client


class QAVectorStore:
    collection_name: str = "qa_child_chunks"

    def __init__(self, client: AsyncMilvusClient) -> None:
        self.client: AsyncMilvusClient = client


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

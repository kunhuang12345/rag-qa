from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from rag_qa.core.config import ModelSettings, settings
from rag_qa.infra.reranker import SiliconFlowRerank


def _create_embeddings(config: ModelSettings, dimensions: int | None = None) -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        model=config.model,
        base_url=config.base_url,
        api_key=config.api_key,
        dimensions=dimensions,
        check_embedding_ctx_length=False,
        chunk_size=32
    )


llm = ChatOpenAI(
    model=settings.llm.model,
    base_url=settings.llm.base_url,
    api_key=settings.llm.api_key,
    use_responses_api=True,
    reasoning={"effort":"high"}
)

ingest_ocr_model = ChatOpenAI(
    model=settings.ingest_ocr.model,
    base_url=settings.ingest_ocr.base_url,
    api_key=settings.ingest_ocr.api_key,
    use_responses_api=False,
)

markdown_restore_model = ChatOpenAI(
    model=settings.markdown_restore.model,
    base_url=settings.markdown_restore.base_url,
    api_key=settings.markdown_restore.api_key,
    use_responses_api=True,
    reasoning={"effort": "low"},
)

embeddings = _create_embeddings(settings.embedding, settings.embedding.dimension)
chunking_embeddings = _create_embeddings(settings.semantic_chunking)

reranker = SiliconFlowRerank(
    model=settings.rerank.model,
    base_url=f"{settings.rerank.base_url.rstrip('/')}/rerank",
    api_key=settings.rerank.api_key,
    top_n=settings.rerank.top_n,
)

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from llama_index.postprocessor.siliconflow_rerank import SiliconFlowRerank

from rag_qa.core.config import ModelSettings, settings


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

embeddings = _create_embeddings(settings.embedding, settings.embedding.dimension)
chunking_embeddings = _create_embeddings(settings.semantic_chunking)

reranker = SiliconFlowRerank(
    model=settings.rerank.model,
    base_url=f"{settings.rerank.base_url.rstrip('/')}/rerank",
    api_key=settings.rerank.api_key.get_secret_value(),
    top_n=settings.rerank.top_n,
)

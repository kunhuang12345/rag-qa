"""后端配置。通过 rag_qa.core.config.settings 访问各组设置。"""

from pathlib import Path
from typing import Annotated
from urllib.parse import quote

from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr, computed_field
from pydantic_settings import BaseSettings

APP_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(APP_ROOT / ".env", encoding="utf-8-sig")

Port = Annotated[int, Field(ge=1, le=65535)]
Secret = Annotated[SecretStr, Field(min_length=1)]


class ServerSettings(BaseSettings):
    host: str
    port: Port
    password: Secret

    @property
    def _address(self) -> str:
        return f"{self.host}:{self.port}"


class DatabaseSettings(ServerSettings, env_prefix="POSTGRES_"):
    db: str
    user: str

    def _build_url(self, scheme: str) -> str:
        user = quote(self.user, safe="")
        password = quote(self.password.get_secret_value(), safe="")
        database = quote(self.db, safe="")
        return f"{scheme}://{user}:{password}@{self._address}/{database}"

    @computed_field(repr=False)
    @property
    def url(self) -> str:
        """SQLAlchemy 异步引擎使用的地址。"""
        return self._build_url("postgresql+asyncpg")

    @computed_field(repr=False)
    @property
    def checkpoint_url(self) -> str:
        """LangGraph checkpointer 使用的 PostgreSQL 连接地址。"""
        return self._build_url("postgresql")


class RedisSettings(ServerSettings, env_prefix="REDIS_"):
    db: int = Field(ge=0)

    @computed_field(repr=False)
    @property
    def url(self) -> str:
        password = quote(self.password.get_secret_value(), safe="")
        return f"redis://:{password}@{self._address}/{self.db}"


class MilvusSettings(BaseSettings, env_prefix="MILVUS_"):
    uri: str
    db_name: str
    user: str
    password: Secret


class S3Settings(BaseSettings, env_prefix="S3_"):
    """RustFS 文档桶。"""

    endpoint_url: str
    region: str
    bucket: str
    access_key_id: Secret
    secret_access_key: Secret


class ModelSettings(BaseSettings):
    model: str
    base_url: str
    api_key: Secret


class LLMSettings(ModelSettings, env_prefix="LLM_"):
    """主模型使用 OpenAI Responses API。"""


class IngestOCRSettings(ModelSettings, env_prefix="INGEST_OCR_"):
    """扫描文档 OCR 模型配置。"""


class MarkdownRestoreSettings(ModelSettings, env_prefix="MARKDOWN_RESTORE_"):
    """Markdown 结构整理模型配置。"""


class EmbeddingSettings(ModelSettings, env_prefix="EMBEDDING_"):
    dimension: int = Field(gt=0)


class SemanticChunkingSettings(ModelSettings, env_prefix="SEMANTIC_CHUNKING_"):
    """语义分块独立使用的向量模型。"""


class RerankSettings(ModelSettings, env_prefix="RERANK_"):
    """候选片段重排模型。"""

    top_n: int = Field(default=5, gt=0)


class AppSettings(BaseSettings, env_prefix="APP_"):
    host: str = "0.0.0.0"
    port: Port = 8000
    cors_allow_origins: list[str] = Field(default_factory=list)


class LoggingSettings(BaseSettings, env_prefix="LOGGING_"):
    level: str = "INFO"


class Settings(BaseModel):
    app: AppSettings = Field(default_factory=AppSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    milvus: MilvusSettings = Field(default_factory=MilvusSettings)
    s3: S3Settings = Field(default_factory=S3Settings)

    llm: LLMSettings = Field(default_factory=LLMSettings)
    ingest_ocr: IngestOCRSettings = Field(default_factory=IngestOCRSettings)
    markdown_restore: MarkdownRestoreSettings = Field(default_factory=MarkdownRestoreSettings)
    embedding: EmbeddingSettings = Field(default_factory=EmbeddingSettings)
    semantic_chunking: SemanticChunkingSettings = Field(default_factory=SemanticChunkingSettings)
    rerank: RerankSettings = Field(default_factory=RerankSettings)


settings = Settings()

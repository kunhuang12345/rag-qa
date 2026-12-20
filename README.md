# RAG-QA

RAG-QA 是基于 FastAPI 和 LangGraph 的知识库问答后端。当前版本提供服务启动、存储连接和最小问答图（`START → END`），支持按 `thread_id` 在 PostgreSQL 中保存和恢复消息。

## 运行环境

| 运行位置 | 工具 | 配置文件 | 启动内容 |
| --- | --- | --- | --- |
| 部署机 | Docker、Docker Compose | `deploy/.env` | PostgreSQL、Redis、RustFS、Milvus |
| 应用机 | Python 3.14、uv | 根目录 `.env` | FastAPI 后端 |

两者可以是同一台机器。后端通过部署机发布的端口连接基础服务，同机部署可用 `127.0.0.1`，分机部署填写应用机能访问的 IP 或域名。

## 快速启动

### 1. 在部署机启动基础服务

从仓库根目录执行 `cd deploy`。首次部署时复制当前目录的配置模板：

| PowerShell | Linux / macOS |
| --- | --- |
| `Copy-Item .env.example .env` | `cp .env.example .env` |

打开刚创建的 `.env`，填写 PostgreSQL、Redis 和 Milvus 密码，以及 RustFS 的三组凭据。保留模板中的三个独立访问账号，每个账号填写至少 8 个字符的密钥。修改已有部署的配置文件不会自动重置已有账号密码。[部署配置模板](deploy/.env.example)

在 `deploy/` 目录执行：

```sh
docker compose up -d
docker compose ps -a
```

等待 `postgres`、`redis`、`rustfs`、`milvus` 均显示 `healthy`。`rustfs-perms`、`milvus-perms` 和 `rustfs-init` 是一次性容器，显示 `Exited (0)` 表示卷权限和存储桶初始化成功。

### 2. 在应用机配置并启动 API

进入**仓库根目录**（含 `pyproject.toml`）。如果上一步在同一终端完成，先执行 `cd ..`。首次启动时复制这一层的模板：

| PowerShell | Linux / macOS |
| --- | --- |
| `Copy-Item .env.example .env` | `cp .env.example .env` |

打开根目录的 `.env`，按下方配置对照填写四项基础服务的地址和凭据，以及模型服务的地址和 API Key。随后执行：

```sh
uv sync --locked
uv run rag-qa
```

### 3. 确认启动成功

看到 `Application startup complete` 后，在应用机打开 [Swagger UI](http://localhost:8000/docs)，或访问 [OpenAPI 描述](http://localhost:8000/openapi.json)。使用自定义 `APP_PORT` 时相应替换端口。

启动过程会检查 PostgreSQL、Redis、Milvus 和 RustFS 文档桶，自动初始化 checkpoint 表并编译问答图。当前版本尚未暴露业务路由，Swagger 页面为空属于预期。模型服务的可用性需要通过实际模型调用验证。

## 配置对照

两份模板分别列出[部署变量](deploy/.env.example)和[应用变量](.env.example)。部署端决定发布端口和服务凭据，应用端填写连接时使用的值。

| 服务 | 应用端配置 | 与部署端的对应关系 |
| --- | --- | --- |
| PostgreSQL | `POSTGRES_HOST` 指向部署机 | `POSTGRES_PORT`（默认 5432）、`POSTGRES_DB`、`POSTGRES_USER`、`POSTGRES_PASSWORD` 两端一致 |
| Redis | `REDIS_HOST` 指向部署机，`REDIS_DB` 默认 0 | `REDIS_PORT`（默认 6379）和 `REDIS_PASSWORD` 两端一致 |
| Milvus | `MILVUS_URI=http://<部署机>:19530`，数据库默认 `default` | URI 使用 `MILVUS_PORT`。模板使用 `root`，其 `MILVUS_PASSWORD` 取部署端的 `MILVUS_ROOT_PASSWORD` |
| RustFS | `S3_ENDPOINT_URL=http://<部署机>:9000`，`S3_BUCKET=rag-documents` | 使用 `RUSTFS_API_PORT`（默认 9000），控制台端口默认为 9001。`S3_ACCESS_KEY_ID` 和 `S3_SECRET_ACCESS_KEY` 分别取 `APP_RUSTFS_ACCESS_KEY` 和 `APP_RUSTFS_SECRET_KEY` |

RustFS 的 `RUSTFS_ROOT_*` 凭据用于管理和初始化，`APP_RUSTFS_*` 用于应用访问文档桶，`MILVUS_RUSTFS_*` 供 Milvus 访问独立的 `rag-vectors` 桶。

| 应用配置 | 填写方式 |
| --- | --- |
| 模型服务 | `LLM_*` 用于主模型（OpenAI Responses API），`EMBEDDING_*` 用于检索向量，`SEMANTIC_CHUNKING_*` 用于分块向量，`RERANK_*` 用于重排。四组均需填写各自的 `MODEL`、`BASE_URL` 和 `API_KEY` |
| API 与日志 | `APP_HOST` 默认监听 `0.0.0.0`，`APP_PORT` 默认 8000，`LOGGING_LEVEL` 默认 `INFO` |
| 浏览器跨域 | `APP_CORS_ALLOW_ORIGINS` 是 JSON 数组，默认 `[]`。开发时允许任意来源可填写 `APP_CORS_ALLOW_ORIGINS=["*"]` |
| LangSmith（可选） | 启用追踪时填写 `LANGSMITH_API_KEY` 和对应端点；本地关闭追踪可设置 `LANGSMITH_TRACING=false` |

## 常用命令

| 操作 | 位置 | 命令 |
| --- | --- | --- |
| 停止 API | 运行后端的终端 | `Ctrl+C` |
| 查看基础服务日志 | `deploy/` | `docker compose logs --tail=100` |
| 停止基础服务并保留数据卷 | `deploy/` | `docker compose stop` |

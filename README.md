# RAG-QA

## 项目简介

RAG-QA 是基于 FastAPI 和 LangGraph 的知识库问答后端。当前版本提供可启动的 API、支持在 PostgreSQL 中保存和恢复对话的最小问答图，以及 Taskiq 异步 worker。

本分支从 `dev` 裁剪而来。会话模块沿用 `modules/chat_threads/`，在 `/api/chat-threads` 下提供创建、列表和详情三个占位接口，均返回 HTTP 501。问答图只连接 `START` 和 `END`。Taskiq 通过 `background_jobs/registry.py` 注册示例队列 `rag_qa:taskiq` 和任务 `rag_qa.example.test`。

业务迁移目录从空版本开始，LangGraph 的 PostgreSQL 检查点表由 checkpointer 初始化。`开发文档/` 中的业务设计对应完整的 `dev` 分支。

## 快速启动

基础服务需要 Docker 和 Docker Compose，API 和 worker 需要 Python 3.14 和 uv。两者可以部署在同一台机器上。

### 1. 启动基础服务

在部署机进入仓库的 `deploy/` 目录。首次启动先将 `.env.example` 复制为 `.env`（PowerShell 用 `Copy-Item .env.example .env`，Linux/macOS 用 `cp .env.example .env`），按下方环境变量说明填写凭据，然后执行：

```sh
docker compose up -d
docker compose ps -a
```

等待 `postgres`、`redis`、`rustfs` 和 `milvus` 均显示 `healthy`。初始化容器 `rustfs-perms`、`milvus-perms` 和 `rustfs-init` 显示 `Exited (0)` 表示成功。

### 2. 启动 API

在应用机进入仓库根目录。首次启动时，用同样的复制命令将**根目录**的 `.env.example` 复制为 `.env`，填写服务连接信息和模型配置，再执行：

```sh
uv sync --locked
uv run rag-qa
```

看到 `Application startup complete` 后，在应用机打开 [Swagger UI](http://localhost:8000/docs)。默认端口为 8000，修改 `APP_PORT` 后请使用对应端口。

### 3. 启动异步 worker

在应用机另开一个终端，从仓库根目录执行：

```sh
uv run rag-qa-workers
```

在对应终端按 `Ctrl+C` 可停止 API 或 worker。

## 环境变量

`deploy/.env` 用于启动基础服务，仓库根目录的 `.env` 供 API 和 worker 连接这些服务。完整变量见[部署模板](deploy/.env.example)和[应用模板](.env.example)。

| 服务 | 应用端变量 | 与部署端的对应关系 |
| --- | --- | --- |
| PostgreSQL | `POSTGRES_HOST`、`POSTGRES_PORT` | 地址指向部署机，端口与部署端一致 |
| PostgreSQL | `POSTGRES_DB`、`POSTGRES_USER`、`POSTGRES_PASSWORD` | 库名、用户和密码与部署端一致 |
| Redis | `REDIS_HOST`、`REDIS_PORT`、`REDIS_PASSWORD` | 地址指向部署机，端口和密码与部署端一致 |
| Milvus | `MILVUS_URI` | 填 `http://<部署机>:<MILVUS_PORT>`，默认端口为 19530 |
| Milvus | `MILVUS_PASSWORD` | 使用模板中的 `root` 账号时，填部署端的 `MILVUS_ROOT_PASSWORD` |
| RustFS | `S3_ENDPOINT_URL`、`S3_BUCKET` | 地址使用部署端的 `RUSTFS_API_PORT`（默认 9000），文档桶为 `rag-documents` |
| RustFS | `S3_ACCESS_KEY_ID`、`S3_SECRET_ACCESS_KEY` | 分别填部署端的 `APP_RUSTFS_ACCESS_KEY` 和 `APP_RUSTFS_SECRET_KEY` |

同机部署时，服务地址可用 `127.0.0.1`。分机部署时，填写应用机可访问的 IP 或域名。RustFS 在部署端为管理员、应用和 Milvus 分别设置独立账号，每个账号的密钥至少 8 个字符。

| 应用配置 | 变量 | 填写方式 |
| --- | --- | --- |
| 模型服务 | `LLM_*`、`EMBEDDING_*`、`SEMANTIC_CHUNKING_*`、`RERANK_*` | 四组均在启动时读取，每组填写 `MODEL`、`BASE_URL` 和 `API_KEY` |
| LangSmith 追踪（可选） | `LANGSMITH_TRACING` | 填 `false` 可关闭追踪 |
| 前端跨域（可选） | `APP_CORS_ALLOW_ORIGINS` | 填 JSON 数组，例如 `["http://localhost:5173"]` |

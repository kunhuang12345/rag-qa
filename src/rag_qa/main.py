import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from rag_qa.agents.qa.graph import build_qa_graph
from rag_qa.background_jobs.manager import close_background_queues, init_background_queues
from rag_qa.core.config import settings
from rag_qa.core.exceptions import AppError
from rag_qa.core.logging import configure_logging, get_logger
from rag_qa.infra.checkpointer import close_checkpointer, init_checkpointer
from rag_qa.infra.database import check_database, close_database
from rag_qa.infra.milvus import close_milvus
from rag_qa.infra.redis_client import check_redis, close_redis
from rag_qa.infra.s3 import close_s3_client, init_s3_client
from rag_qa.modules.chat.router import router as chat_router
from rag_qa.modules.chat_threads.router import router as chat_threads_router
from rag_qa.modules.materials.router import router as materials_router
from rag_qa.rag.qa_vector_store import init_qa_vector_store

configure_logging(settings.logging.level, process="server")
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    logger.info("应用启动")
    try:
        await check_database()
        await check_redis()
        await init_qa_vector_store()
        app.state.background_queues = await init_background_queues()
        app.state.checkpointer = await init_checkpointer()
        app.state.qa_graph = await build_qa_graph(app.state.checkpointer)
        app.state.s3_client = await init_s3_client()
        yield
    finally:
        await close_background_queues()
        await close_milvus()
        await close_s3_client()
        await close_checkpointer()
        await close_redis()
        await close_database()
        logger.info("应用关闭")


app = FastAPI(lifespan=lifespan)
app.include_router(chat_threads_router)
app.include_router(chat_router)
app.include_router(materials_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.app.cors_allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,
)


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )


def main() -> None:
    uvicorn.run(
        app,
        host=settings.app.host,
        port=settings.app.port,
        log_config=None,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )


if __name__ == "__main__":
    main()

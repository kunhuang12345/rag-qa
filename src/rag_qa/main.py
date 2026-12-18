from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from rag_qa.core.config import settings
from rag_qa.core.logging import configure_logging, get_logger
from rag_qa.infra.database import check_database, close_database

configure_logging(settings.logging.level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    logger.info("应用启动")
    try:
        await check_database()
        yield
    finally:
        await close_database()
        logger.info("应用关闭")


app = FastAPI(lifespan=lifespan)


def main() -> None:
    uvicorn.run(app, host=settings.app.host, port=settings.app.port)


if __name__ == "__main__":
    main()

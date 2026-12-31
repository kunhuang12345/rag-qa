from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.modules.materials.models import Material


class MaterialRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, material: Material) -> None:
        raise NotImplementedError

    async def list_materials(self, offset: int, limit: int) -> tuple[list[Material], int]:
        raise NotImplementedError

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.modules.materials.models import Material


class MaterialRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def exists_by_name(self, material_name: str) -> bool:
        statement = select(Material.id).where(Material.material_name == material_name)
        return await self.session.scalar(statement) is not None

    def add(self, material: Material) -> None:
        self.session.add(material)

    async def list_materials(self, offset: int, limit: int) -> tuple[list[Material], int]:
        statement = (
            select(Material)
            .order_by(Material.created_at.desc(), Material.id.desc())
            .offset(offset)
            .limit(limit)
        )
        rows = await self.session.scalars(statement)
        count = select(func.count()).select_from(Material)
        total = (await self.session.execute(count)).scalar_one()
        return list(rows), total

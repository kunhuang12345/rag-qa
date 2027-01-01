from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_qa.modules.materials.dto import QAMaterial
from rag_qa.modules.materials.enums import MaterialStatus
from rag_qa.modules.materials.models import Material


class MaterialRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def exists_by_name(self, material_name: str) -> bool:
        statement = select(Material.id).where(Material.material_name == material_name)
        return await self.session.scalar(statement) is not None

    def add(self, material: Material) -> None:
        self.session.add(material)

    async def list_material_summaries(self) -> list[QAMaterial]:
        statement = select(Material.material_name, Material.desc, Material.status)
        rows = await self.session.execute(statement)
        return [
            QAMaterial(material_name=name, desc=desc, status=status)
            for name, desc, status in rows
        ]

    async def set_ingest_status(
        self, material_id: UUID, status: MaterialStatus, error_message: str | None = None
    ) -> None:
        statement = select(Material).where(Material.id == material_id)
        material = (await self.session.scalars(statement)).one()
        material.status = status
        material.error_message = error_message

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

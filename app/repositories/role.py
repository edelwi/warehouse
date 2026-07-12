from typing import Sequence

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.schemas import role

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

class RolesRepository(SQLAlchemyAsyncRepositoryService[models.Role]):
    class BaseRepository(SQLAlchemyAsyncRepository[models.Role]):
        model_type = models.Role

    repository_type = BaseRepository

    async def list_roles(self) -> Sequence[models.Role]:
        return await self.get_many(models.Role)

    async def add_role(self, roles: list[role.RoleCreate]) -> Sequence[models.Role]:
        return await self.create_many([models.Role(**_role.model_dump()) for _role in roles])

    async def upsert_role(self, roles: list[role.Role]) -> Sequence[models.Role]:
        return await self.upsert_many(
            [models.Role(**_role.model_dump(exclude={"role_id"})) for _role in roles],
        )

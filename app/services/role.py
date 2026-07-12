from typing import Sequence
from typing import TYPE_CHECKING

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.repositories.role import RoleRepository
from app.schemas import role

if TYPE_CHECKING:
    pass

class RolesService(SQLAlchemyAsyncRepositoryService[models.Role]):

    repository_type = RoleRepository

    async def list_roles(self) -> Sequence[models.Role]:
        return await self.get_many(models.Role)

    async def add_role(self, roles: list[role.RoleCreate]) -> Sequence[models.Role]:
        return await self.create_many([models.Role(**_role.model_dump()) for _role in roles])

    async def upsert_role(self, roles: list[role.Role]) -> Sequence[models.Role]:
        return await self.upsert_many(
            [models.Role(**_role.model_dump(exclude={"role_id"})) for _role in roles],
        )

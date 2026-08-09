from uuid import UUID

from pydantic import BaseModel


class ServerInfo(BaseModel):
    name: str
    version: str
    features: list[str]


class CurrentUserResource(BaseModel):
    authenticated: bool
    user: CurrentUserInfo | None


class CurrentUserInfo(BaseModel):
    id: UUID
    email: str
    permissions: list[str]
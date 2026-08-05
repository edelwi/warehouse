from pydantic import BaseModel


class ServerInfo(BaseModel):
    name: str
    version: str
    features: list[str]

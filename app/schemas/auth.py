from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, ConfigDict

from app.enums.authorization_scheme import AuthorizationScheme
from app.enums.token_type import TokenType
from app.schemas import Base


class TokenPayload(Base):
    sub: UUID
    jti: UUID
    type: TokenType

    iss: str
    aud: str

    iat: datetime
    exp: datetime

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

class TokenPair(Base):
    access_token: str
    refresh_token: str
    token_type: AuthorizationScheme = AuthorizationScheme.BEARER

    model_config = ConfigDict(
        frozen=True,
    )


class LoginRequest(Base):
    email: EmailStr
    password: str


class RefreshRequest(Base):
    refresh_token: str


class IssuedToken(Base):
    token: str
    payload: TokenPayload

    model_config = ConfigDict(
        frozen=True,
    )


class LogoutRequest(Base):
    refresh_token: str
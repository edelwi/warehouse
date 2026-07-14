from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import jwt

from app.enums.token_type import TokenType
from app.exceptions.auth import ExpiredTokenError, InvalidTokenError, InvalidTokenTypeError
from app.schemas import TokenPayload
from app.schemas.auth import IssuedToken
from app.services.clock import Clock
from app.settings import settings
from uuid6 import uuid7

from typing import Literal


class JwtService:

    def __init__(
        self,
        *,
        settings: settings,
        clock: Clock,
    ) -> None:
        self.settings = settings
        self.clock = clock

    def require_type(
            self,
            payload: TokenPayload,
            token_type: TokenType,
    ) -> None:
        if payload.type is not token_type:
            raise InvalidTokenTypeError()

    def _create_token(
            self,
            *,
            user_id: UUID,
            token_type: TokenType,
            ttl: timedelta,
            # additional_claims: Mapping[str, Any] | None = None,
    ) -> IssuedToken:
        # now = self.clock.now()
        now = self.clock.now().replace(microsecond=0)  # JWT doesn't store it

        payload = TokenPayload(
            sub=user_id,
            jti=uuid7(),
            type=token_type,
            iss=self.settings.jwt_issuer,
            aud=self.settings.jwt_audience,
            iat=now,
            exp=now + ttl,
        )

        # claims = payload.model_dump(mode="json")
        claims = {
            "sub": str(payload.sub),
            "jti": str(payload.jti),
            "type": payload.type.value,
            "iss": payload.iss,
            "aud": payload.aud,
            "iat": payload.iat,
            "exp": payload.exp,
        }
        token = jwt.encode(
            claims,
            self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm,
        )

        return IssuedToken(
            token=token,
            payload=payload,
        )

    def create_access_token(
            self,
            *,
            user_id: UUID,
            additional_claims: Mapping[str, Any] | None = None,
    ) -> IssuedToken:
        return self._create_token(
            user_id=user_id,
            token_type=TokenType.ACCESS,
            ttl=self.settings.jwt_access_token_ttl,
        )

    def create_refresh_token(
            self,
            *,
            user_id: UUID,
            additional_claims: Mapping[str, Any] | None = None,
    ) -> IssuedToken:
        return self._create_token(
            user_id=user_id,
            token_type=TokenType.REFRESH,
            ttl=self.settings.jwt_refresh_token_ttl,
        )

    def decode(
            self,
            token: str,
    ) -> IssuedToken:
        try:
            claims = jwt.decode(
                token,
                self.settings.jwt_secret_key,
                algorithms=[self.settings.jwt_algorithm],
                issuer=self.settings.jwt_issuer,
                audience=self.settings.jwt_audience,
                options={
                    "verify_exp": False,  # we'll test it manually
                },
            )
        except jwt.InvalidTokenError as exc:
            raise InvalidTokenError() from exc

        payload = TokenPayload.model_validate(claims)

        if payload.exp <= self.clock.now():
            raise ExpiredTokenError()

        return IssuedToken(
            token=token,
            payload=payload,
        )


    def decode_refresh_token(
            self,
            token: str,
    ) -> IssuedToken:
        issued = self.decode(token)
        self.require_type(
            issued.payload,
            TokenType.REFRESH,
        )
        return issued

    def get_user_id(
            self,
            payload: TokenPayload,
    ) -> UUID:
        return payload.sub

    def decode_access_token(
            self,
            token: str,
    ) -> IssuedToken:
        issued = self.decode(token)
        self.require_type(
            issued.payload,
            TokenType.ACCESS,
        )
        return issued

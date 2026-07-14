from app import models
from app.auth.current_user import CurrentUser
from app.enums.permission_code import PermissionCode
from app.enums.token_type import TokenType
from app.exceptions.auth import InvalidCredentials, UserInactive
from app.schemas import auth
from app.schemas.auth import TokenPair

from app.services import UsersService, PasswordService, JwtService, RefreshTokensService


class AuthService:
    def __init__(
            self,
            *,
            users_service: UsersService,
            refresh_tokens_service: RefreshTokensService,
            password_service: PasswordService,
            jwt_service: JwtService,
    ) -> None:
        self.users_service = users_service
        self.refresh_tokens_service = refresh_tokens_service
        self.password_service = password_service
        self.jwt_service = jwt_service

    def _permissions(
            self,
            user: models.User,
    ) -> frozenset[str]:
        return frozenset(
            permission.code
            for role in user.roles
            for permission in role.permissions
        )

    def build_current_user(
            self,
            user: models.User,
    ) -> CurrentUser:
        return CurrentUser(
            id=user.id,
            email=user.email,
            permissions=frozenset(
                PermissionCode(permission.code)
                for role in user.roles
                for permission in role.permissions
            ),
        )

    async def login(
            self,
            request: auth.LoginRequest,
    ) -> auth.TokenPair:
        user = await self.users_service.get_by_email(
            request.email,
        )

        if user is None:
            raise InvalidCredentials()

        if not user.is_active:
            raise UserInactive()

        if not self.password_service.verify(
                request.password,
                user.password_hash,
        ):
            raise InvalidCredentials()

        access = self.jwt_service.create_access_token(
            user_id=user.id,
        )

        refresh = self.jwt_service.create_refresh_token(
            user_id=user.id,
        )

        await self.refresh_tokens_service.issue(
            user_id=user.id,
            token=refresh,
        )

        return TokenPair(
            access_token=access.token,
            refresh_token=refresh.token,
        )


    async def authenticate(
            self,
            access_token: str,
    ) -> CurrentUser:

        issued = self.jwt_service.decode(access_token)

        self.jwt_service.require_type(
            issued.payload,
            TokenType.ACCESS,
        )

        user = await self.users_service.require_with_permissions(
            issued.payload.sub,
        )

        if user is None:
            raise InvalidCredentials()

        if not user.is_active:
            raise UserInactive()

        return self.build_current_user(user)

    # async def refresh(
    #         self,
    #         refresh_token: str,
    # ) -> auth.TokenPair:
    #     issued = self.jwt_service.decode(refresh_token)
    #
    #     self.jwt_service.require_type(
    #         issued.payload,
    #         TokenType.REFRESH,
    #     )
    #
    #     stored_token = await self.refresh_tokens_service.get_by_jti(
    #         issued.payload.jti,
    #     )
    #
    #     if stored_token is None:
    #         raise InvalidCredentials()
    #
    #     if stored_token.revoked_at is not None:
    #         raise InvalidCredentials()
    #
    #     if stored_token.expires_at <= self.clock.now():
    #         raise InvalidCredentials()
    #
    #     user = await self.users_service.fetch(
    #         issued.payload.sub,
    #     )
    #
    #     if not user.is_active:
    #         raise UserInactive()
    #
    #     access = self.jwt_service.create_access_token(
    #         user_id=user.id,
    #     )
    #
    #     refresh = self.jwt_service.create_refresh_token(
    #         user_id=user.id,
    #     )
    #
    #     await self.refresh_tokens_service.revoke(
    #         stored_token,
    #     )
    #
    #     await self.refresh_tokens_service.issue(
    #         user_id=user.id,
    #         token=refresh,
    #     )
    #
    #     return auth.TokenPair(
    #         access_token=access.token,
    #         refresh_token=refresh.token,
    #     )

    async def refresh(
            self,
            request: auth.RefreshRequest,
    ) -> auth.TokenPair:
        issued = self.jwt_service.decode_refresh_token(
            request.refresh_token,
        )

        stored = await self.refresh_tokens_service.get_by_jti(
            issued.payload.jti,
        )

        if stored is None:
            raise InvalidCredentials()

        if stored.revoked_at is not None:
            raise InvalidCredentials()

        if stored.expires_at <= self.clock.now():
            raise InvalidCredentials()

        user = await self.users_service.require(
            issued.payload.sub,
        )

        if not user.is_active:
            raise UserInactive()

        access = self.jwt_service.create_access_token(
            user_id=user.id,
        )

        refresh = self.jwt_service.create_refresh_token(
            user_id=user.id,
        )

        await self.refresh_tokens_service.rotate(
            old_token=stored,
            user_id=user.id,
            token=refresh,
        )

        return auth.TokenPair(
            access_token=access.token,
            refresh_token=refresh.token,
        )

    # async def logout(
    #         self,
    #         refresh_token: str,
    # ) -> None:
    #     issued = self.jwt_service.decode(refresh_token)
    #
    #     self.jwt_service.require_type(
    #         issued.payload,
    #         TokenType.REFRESH,
    #     )
    #
    #     stored_token = await self.refresh_tokens_service.get_by_jti(
    #         issued.payload.jti,
    #     )
    #
    #     if stored_token is None:
    #         return
    #
    #     if stored_token.revoked_at is not None:
    #         return
    #
    #     await self.refresh_tokens_service.revoke(
    #         stored_token,
    #     )

    async def logout(
            self,
            request: auth.LogoutRequest,
    ) -> None:
        issued = self.jwt_service.decode_refresh_token(
            request.refresh_token,
        )

        await self.refresh_tokens_service.revoke_by_jti(
            issued.payload.jti,
        )

    async def me(
            self,
            current_user: CurrentUser,
    ) -> CurrentUser:
        return current_user

    # async def logout_all(...)
    #     ...
    #
    # async def change_password(...)
    #     ...
    #
    # async def verify_email(...)
    #     ...
    #
    # async def request_password_reset(...)
    #     ...
    #
    # async def reset_password(...)
    #     ...
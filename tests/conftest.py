import typing
from dataclasses import dataclass
from datetime import datetime, UTC, timedelta
from pathlib import Path

import modern_di_fastapi
import pytest
import pytest_asyncio
from aiokafka import AIOKafkaProducer
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient, Response
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from sqlalchemy.ext.asyncio import AsyncSession

from app import ioc, models
from app.application import build_app
from app.enums.permission_code import PermissionCode, ADMIN_PERMISSIONS
from app.mcp.server import create_mcp
from app.messaging.kafka_event_bus import KafkaEventBus
from app.resources.db import create_sa_engine, create_session
from app.resources.kafka import create_kafka_producer
from app.services import (
    UsersService,
    RolesService,
    JwtService,
    PasswordService,
    Clock,
    PermissionsService,
    RefreshTokensService,
    TokenHasher,
    PasswordPolicy,
    AuthService, LogsService,
)
from app.messaging.event_bus import EventBus
from app.services.file import FilesService
from app.services.inventory import InventoriesService
from app.services.outbox import OutboxService
from app.services.product import ProductsService
from app.services.stock_movement import StockMovementsService
from app.services.storage.local import LocalStorageService
from app.services.warehouse import WarehousesService
from app.settings import PasswordPolicySettings, TestSettings
from tests.factories.permission import PermissionFactory
from tests.factories.role import RoleFactory
from tests.factories.user import UserFactory
from sqlalchemy.ext import asyncio as sa

from tests.mcp.conftest import make_test_mcp, create_mcp_test_engine
from tests.mcp.container import build_test_mcp_container

if typing.TYPE_CHECKING:
    import fastapi
    import modern_di

settings = TestSettings()

def create_test_engine() -> sa.AsyncEngine:
    return sa.create_async_engine(
        url=settings.db_dsn,
        echo=settings.service_debug,
        echo_pool=settings.service_debug,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=settings.db_pool_pre_ping,
    )


@dataclass(slots=True)
class LoginResult:
    response: Response
    user: models.User
    password: str
    body: dict | None = None

    @property
    def access_token(self) -> str:
        return self.body["access_token"]

    @property
    def refresh_token(self) -> str:
        return self.body["refresh_token"]

    @property
    def auth_header(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
        }


# @pytest.fixture
# async def app() -> typing.AsyncIterator[fastapi.FastAPI]:
#     app_ = build_app()
#     async with LifespanManager(app_):
#         yield app_


@pytest.fixture
async def app(
    mcp_container: modern_di.Container,
) -> typing.AsyncIterator[fastapi.FastAPI]:
    mcp_server = create_mcp(mcp_container)

    app_ = build_app(mcp_server)

    async with LifespanManager(app_):
        yield app_

@pytest.fixture
async def client(app: fastapi.FastAPI) -> typing.AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
async def di_container(
    app: fastapi.FastAPI,
) -> typing.AsyncIterator[modern_di.Container]:
    container = modern_di_fastapi.fetch_di_container(app)
    try:
        yield container
    finally:
        await container.close_async()



# @pytest.fixture
# async def db_session(
#     di_container: modern_di.Container,
# ) -> typing.AsyncIterator[AsyncSession]:
#     engine = create_sa_engine()
#     connection = await engine.connect()
#     transaction = await connection.begin()
#     di_container.override(ioc.Dependencies.database_engine, connection)
#
#     try:
#         yield AsyncSession(
#             connection,
#             expire_on_commit=False,
#             autoflush=False,
#             join_transaction_mode="create_savepoint",
#         )
#     finally:
#         if connection.in_transaction():
#             await transaction.rollback()
#         await connection.close()
#         await engine.dispose()
#         di_container.reset_override()

@pytest.fixture
async def db_session(
    di_container: modern_di.Container,
) -> typing.AsyncIterator[AsyncSession]:
    engine = create_sa_engine()
    connection = await engine.connect()
    transaction = await connection.begin()
    import sqlalchemy as sa2
    session = AsyncSession(
        connection,
        expire_on_commit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )

    di_container.override(
        ioc.Dependencies.database_engine,
        connection,
    )

    result = await session.execute(
        sa2.text(
            "SELECT code FROM permissions ORDER BY code"
        )
    )
    print("PERMISSIONS AT TEST START:", result.scalars().all())

    try:
        yield session
    finally:
        print(
            "BEFORE ROLLBACK:",
            connection.in_transaction(),
            transaction,
        )

        if connection.in_transaction():
            await transaction.rollback()

        print(
            "AFTER ROLLBACK:",
            connection.in_transaction(),
        )

        await session.close()
        await connection.close()
        await engine.dispose()
        di_container.reset_override()

from alembic import command
from alembic.config import Config


# def run_migrations() -> None:
#     alembic_cfg = Config("alembic.ini")
#     # alembic_cfg.set_main_option(
#     #     "sqlalchemy.url",
#     #     settings.db_dsn.replace("+asyncpg", ""),
#     # )
#     alembic_cfg.attributes["db_dsn"] = settings.db_dsn
#     command.upgrade(alembic_cfg, "head")

# def run_migrations() -> None:
#     # Reset test database schema.
#     import sqlalchemy as sa2
#     engine = sa2.create_engine(
#         settings.db_dsn.replace("+asyncpg", ""),
#     )
#
#     with engine.begin() as connection:
#         connection.execute(
#             sa2.text("DROP SCHEMA public CASCADE"),
#         )
#         connection.execute(
#             sa2.text("CREATE SCHEMA public"),
#         )
#
#     engine.dispose()
#     print(f">>> DB: {settings.db_dsn}")
#     alembic_cfg = Config("alembic.ini")
#     alembic_cfg.attributes["db_dsn"] = settings.db_dsn
#
#     command.upgrade(alembic_cfg, "head")


def run_migrations() -> None:
    import sqlalchemy as sa2
    engine = sa2.create_engine(
        settings.db_dsn.replace("+asyncpg", ""),
    )

    with engine.begin() as connection:
        connection.execute(sa2.text("DROP SCHEMA public CASCADE"))
        connection.execute(sa2.text("CREATE SCHEMA public"))

    engine.dispose()

    alembic_cfg = Config("alembic.ini")
    alembic_cfg.attributes["db_dsn"] = settings.db_dsn

    command.upgrade(alembic_cfg, "head")

    engine = sa2.create_engine(
        settings.db_dsn.replace("+asyncpg", ""),
    )

    with engine.connect() as connection:
        result = connection.execute(
            sa2.text("SELECT code FROM permissions ORDER BY code")
        )
        print(
            "PERMISSIONS AFTER MIGRATIONS:",
            result.scalars().all(),
        )

    engine.dispose()

@pytest.fixture(scope="session", autouse=True)
def migrate_test_database():
    run_migrations()



@pytest.fixture(autouse=True)
async def set_async_session_in_base_sqlalchemy_factory(
    db_session: AsyncSession,
) -> typing.AsyncIterator[None]:
    try:
        SQLAlchemyFactory.__async_session__ = db_session
        yield
    finally:
        SQLAlchemyFactory.__async_session__ = None


@pytest.fixture
def users_service(
    db_session: AsyncSession,
    roles_service: RolesService,
    password_service: PasswordService,
) -> UsersService:
    return UsersService(
        session=db_session,
        auto_commit=True,
        roles_service=roles_service,
        password_service=password_service,
        password_policy=PasswordPolicy(settings=PasswordPolicySettings()),
    )

@pytest.fixture
def storage_service(
    db_session: AsyncSession,
) -> LocalStorageService:
    return LocalStorageService(
        media_root=Path("./media"),
        media_url="/media",
    )


@pytest.fixture
def files_service(
    db_session: AsyncSession,
    storage_service: LocalStorageService,
    products_service: ProductsService,
    logs_service: LogsService,
) -> FilesService:
    return FilesService(
        session=db_session,
        auto_commit=True,
        storage_service=storage_service,
        products_service=products_service,
        logs_service=logs_service,
    )


@pytest.fixture
def jwt_service(
    db_session: AsyncSession,
) -> JwtService:
    return JwtService(
        settings=settings,
        clock=Clock(),
    )


@pytest.fixture
def password_service() -> PasswordService:
    return PasswordService()

@pytest.fixture
def logs_service(
        db_session: AsyncSession,
) -> LogsService:
    return LogsService(
        session=db_session,
        auto_commit=True,
    )

@pytest.fixture
def permissions_service(
    db_session: AsyncSession,
) -> PermissionsService:
    return PermissionsService(
        session=db_session,
        auto_commit=True,
    )


@pytest.fixture
def roles_service(
    db_session: AsyncSession,
    permissions_service: PermissionsService,
) -> RolesService:
    return RolesService(
        session=db_session,
        auto_commit=True,
        permissions_service=permissions_service
    )


@pytest.fixture
def clock() -> Clock:
    return Clock()




@pytest.fixture
def refresh_tokens_service(
    db_session: AsyncSession,
) -> RefreshTokensService:
    return RefreshTokensService(
        session=db_session,
        auto_commit=True,
        token_hasher=TokenHasher(),
        clock=Clock(),
    )


@pytest.fixture
def warehouses_service(
    db_session: AsyncSession,
    logs_service: LogsService,
) -> WarehousesService:
    return WarehousesService(
        session=db_session,
        auto_commit=True,
        logs_service=logs_service,
    )

@pytest.fixture
def outbox_service(
        db_session: AsyncSession,
) -> OutboxService:
    return OutboxService(
        session=db_session,
        auto_commit=True,
    )

@pytest.fixture
def products_service(
    db_session: AsyncSession,
    logs_service: LogsService,
    outbox_service: OutboxService,
) -> ProductsService:
    return ProductsService(
        session=db_session,
        auto_commit=True,
        logs_service=logs_service,
        outbox_service=outbox_service,
    )


@pytest.fixture
def inventories_service(
    db_session: AsyncSession,
) -> InventoriesService:
    return InventoriesService(
        session=db_session,
        auto_commit=True,
    )

@pytest_asyncio.fixture
async def kafka_producer() -> AIOKafkaProducer:
    async for producer in create_kafka_producer():
        yield producer


@pytest.fixture
def event_bus(
    kafka_producer: AIOKafkaProducer,
) -> KafkaEventBus:
    return KafkaEventBus(
        producer=kafka_producer,
    )


@pytest.fixture
def stock_movements_service(
    db_session: AsyncSession,
    warehouses_service: WarehousesService,
    inventories_service: InventoriesService,
    products_service: ProductsService,
    logs_service: LogsService,
    # event_bus: EventBus,
    outbox_service: OutboxService,
) -> StockMovementsService:
    return StockMovementsService(
        session=db_session,
        auto_commit=True,
        warehouses_service=warehouses_service,
        inventories_service=inventories_service,
        products_service=products_service,
        logs_service=logs_service,
        # event_bus=event_bus,
        outbox_service=outbox_service,
    )


@pytest.fixture
def auth_service(
    users_service: UsersService,
    refresh_tokens_service: RefreshTokensService,
    jwt_service: JwtService,
    password_service: PasswordService,
) -> AuthService:
    return AuthService(
        users_service=users_service,
        refresh_tokens_service=refresh_tokens_service,
        password_service=password_service,
        jwt_service=jwt_service,
    )


class FrozenClock(Clock):

    def __init__(
        self,
        now: datetime | None = None,
    ) -> None:
        self._now = now or datetime.now(UTC)

    def now(self) -> datetime:
        return self._now

    def set(
        self,
        now: datetime,
    ) -> None:
        self._now = now

    def advance(
        self,
        **kwargs,
    ) -> None:
        self._now += timedelta(**kwargs)


@pytest.fixture
def frozen_clock():
    return FrozenClock()



@pytest.fixture
async def login(
    client: AsyncClient,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    async def _login(
        *,
        permissions: typing.Sequence[PermissionCode] = (),
        is_active: bool = True,
    ) -> dict[str, typing.Any]:

        permission_models = [
            await PermissionFactory.create_async(
                code=permission.value,
            )
            for permission in permissions
        ]

        role = await RoleFactory.create_async(
            permissions=permission_models,
        )

        password = "Secret123!"

        user = await UserFactory.create_async(
            roles=[role],
            is_active=is_active,
            password_hash=password_service.hash(password),
        )

        response = await client.post(
            "/api/login",
            json={
                "email": user.email,
                "password": password,
            },
        )

        return {
            "response": response,
            "user": user,
            "password": password,
            "body": response.json() if response.status_code == 200 else None,
        }

    return _login


@pytest.fixture
async def login_user(
    client: AsyncClient,
    password_service: PasswordService,
    set_async_session_in_base_sqlalchemy_factory,
):
    async def _login(
        *,
        permissions: typing.Sequence[PermissionCode] = (),
        is_active: bool = True,
    ) -> LoginResult:

        permission_models = [
            await PermissionFactory.create_async(
                code=permission.value,
            )
            for permission in permissions
        ]

        role = await RoleFactory.create_async(
            permissions=permission_models,
        )

        password = "Secret123!"

        user = await UserFactory.create_async(
            roles=[role],
            is_active=is_active,
            password_hash=password_service.hash(password),
        )

        response = await client.post(
            "/api/login",
            json={
                "email": user.email,
                "password": password,
            },
        )
        print(
            "CREATING PERMISSIONS:",
            [permission.value for permission in permissions],
        )
        return LoginResult(
            response=response,
            user=user,
            password=password,
            body=response.json() if response.status_code == 200 else None,
        )

    return _login


@pytest.fixture
async def admin_token(
    login_user: LoginResult,
):
    auth = await login_user(
        permissions=ADMIN_PERMISSIONS,
    )
    return auth.auth_header


@pytest.fixture
async def login_simple(
    client: AsyncClient,
    email: str,
    password: str,
) -> dict[str, str]:
    response = await client.post(
        "/api/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200

    return response.json()


async def create_permissions(
    *codes: PermissionCode,
) -> list[models.Permission]:
    return [await PermissionFactory.create_async(code=code.value) for code in codes]


async def create_role(
    *codes: PermissionCode,
    **kwargs,
) -> models.Role:
    permissions = await create_permissions(*codes)

    return await RoleFactory.create_async(
        permissions=permissions,
        **kwargs,
    )


async def create_user(
    *roles: models.Role,
    **kwargs,
) -> models.User:
    return await UserFactory.create_async(
        roles=list(roles),
        **kwargs,
    )



@pytest.fixture
async def just_user():
    return await UserFactory.create_async()


@pytest.fixture
def mcp_container(mcp_db_session):
    return build_test_mcp_container(mcp_db_session)


@pytest.fixture
async def mcp_db_session() -> typing.AsyncIterator[AsyncSession]:
    engine = create_mcp_test_engine()

    connection = await engine.connect()
    transaction = await connection.begin()

    session = AsyncSession(
        connection,
        expire_on_commit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        await session.close()

        if transaction.is_active:
            await transaction.rollback()

        await connection.close()
        await engine.dispose()

import dataclasses
import typing

import modern_di
import modern_di_fastapi
from advanced_alchemy.exceptions import DuplicateKeyError, NotFoundError
from fastapi.routing import _merge_lifespan_context
from fastapi.staticfiles import StaticFiles
from fastmcp import FastMCP
from lite_bootstrap import FastAPIBootstrapper
from opentelemetry.instrumentation.asyncpg import AsyncPGInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

from app import exceptions, ioc, auth
from app.api import (
    roles,
    users,
    logs,
    permissions,
    auth,
    warehouses,
    products,
    stock_movements,
    inventories,
)
from app.exceptions.base import ApplicationError
from app.mcp.server import create_mcp
from app.settings import settings

if typing.TYPE_CHECKING:
    import fastapi


def setup_mcp(
    app: fastapi.FastAPI,
    mcp_server: FastMCP,
) -> None:
    mcp_app = mcp_server.http_app(path="/")

    app.router.lifespan_context = _merge_lifespan_context(
        app.router.lifespan_context,
        mcp_app.lifespan,
    )

    app.mount("/api/mcp", mcp_app)


def include_routers(app: fastapi.FastAPI) -> None:
    app.include_router(roles.ROUTER, prefix="/api")
    app.include_router(permissions.ROUTER, prefix="/api")
    app.include_router(users.ROUTER, prefix="/api")
    app.include_router(logs.ROUTER, prefix="/api")
    app.include_router(auth.ROUTER, prefix="/api")
    app.include_router(warehouses.ROUTER, prefix="/api")
    app.include_router(products.ROUTER, prefix="/api")
    app.include_router(stock_movements.ROUTER, prefix="/api")
    app.include_router(inventories.ROUTER, prefix="/api")


def build_app(
    mcp_server: FastMCP | None = None,
    di_container: modern_di.Container | None = None,
) -> fastapi.FastAPI:
    if di_container is None:
        di_container = modern_di.Container(
            groups=[ioc.Dependencies],
            validate=True,
        )
    bootstrap_config = dataclasses.replace(
        settings.api_bootstrapper_config,
        opentelemetry_instrumentors=[
            SQLAlchemyInstrumentor(),
            AsyncPGInstrumentor(capture_parameters=True),
        ],
    )

    bootstrapper = FastAPIBootstrapper(
        bootstrap_config=bootstrap_config,
    )

    app: fastapi.FastAPI = bootstrapper.bootstrap()

    modern_di_fastapi.setup_di(
        app,
        di_container,
    )

    include_routers(app)

    # MCP
    if mcp_server is None:
        mcp_server = create_mcp(di_container)

    setup_mcp(app, mcp_server)

    # Static
    app.mount(
        settings.media_url,
        StaticFiles(
            directory=settings.media_root,
        ),
        name="media",
    )
    app.add_exception_handler(
        ApplicationError,
        exceptions.application_exception_handler,  # ty: ignore[invalid-argument-type]
    )
    app.add_exception_handler(
        DuplicateKeyError,
        exceptions.duplicate_key_error_handler,  # ty: ignore[invalid-argument-type]
    )
    app.add_exception_handler(
        NotFoundError,
        exceptions.not_found_error_handler,  # ty: ignore[invalid-argument-type]
    )

    return app

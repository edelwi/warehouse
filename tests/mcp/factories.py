import modern_di

from app.services.product import ProductsService


# def build_test_mcp_container(
#     session,
# ):
#     container = modern_di.Container()
#
#     container.register_instance(
#         session,
#     )
#
#     container.register(
#         ProductsService,
#     )
#
#     return container
from sqlalchemy.ext import asyncio as sa

def create_test_session(
    connection: sa.AsyncConnection,
) -> sa.AsyncSession:
    return sa.AsyncSession(
        connection,
        expire_on_commit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )

import modern_di
from modern_di import Group, providers, Scope
from sqlalchemy.ext import asyncio as sa

from app.services import LogsService
from app.services.outbox import OutboxService
from app.services.product import ProductsService


# def build_test_mcp_container(session):
#     class MCPDependencies(Group):
#         logs_service = providers.Factory(
#             scope=Scope.REQUEST,
#             creator=LogsService,
#             kwargs={
#                 "session": session,
#                 "auto_commit": False,
#             },
#         )
#
#         outbox_service = providers.Factory(
#             scope=Scope.REQUEST,
#             creator=OutboxService,
#             kwargs={
#                 "session": session,
#                 "auto_commit": False,
#             },
#         )
#
#         products_service = providers.Factory(
#             scope=Scope.REQUEST,
#             creator=ProductsService,
#             kwargs={
#                 "session": session,
#                 "auto_commit": False,
#                 "logs_service": logs_service,
#                 "outbox_service": outbox_service,
#             },
#         )
#
#
#     return modern_di.Container(
#         groups=[MCPDependencies],
#         validate=True,
#     )

def build_test_mcp_container(db_session):
    import modern_di
    from modern_di import providers

    from app.services.log import LogsService
    from app.services.outbox import OutboxService
    from app.services.product import ProductsService

    def get_session() -> sa.AsyncSession:
        print(
            "!!! TEST get_session !!!",
            id(db_session),
            id(db_session.bind),
        )
        return db_session

    class TestDependencies(modern_di.Group):
        session = providers.Factory(
            creator=get_session,
            scope=modern_di.Scope.REQUEST,
        )

        logs_service = providers.Factory(
            scope=modern_di.Scope.REQUEST,
            creator=LogsService,
            kwargs={
                "session": session,
                "auto_commit": False,
            },
        )

        outbox_service = providers.Factory(
            scope=modern_di.Scope.REQUEST,
            creator=OutboxService,
            kwargs={
                "session": session,
                "auto_commit": False,
            },
        )

        products_service = providers.Factory(
            scope=modern_di.Scope.REQUEST,
            creator=ProductsService,
            kwargs={
                "session": session,
                "auto_commit": False,
                "logs_service": logs_service,
                "outbox_service": outbox_service,
            },
        )

    return modern_di.Container(
        groups=[TestDependencies],
        validate=True,
    )
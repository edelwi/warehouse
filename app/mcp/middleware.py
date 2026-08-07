from fastmcp.server.middleware import Middleware
from modern_di import Scope
from sqlalchemy.ext.asyncio import AsyncSession

from app.mcp.enums.mcp_state import McpState


class ModernDIMiddleware(Middleware):

    async def on_call_tool(self, context, call_next):
        app_container = context.fastmcp_context.lifespan_context["container"]
        print(
            "!!! MIDDLEWARE APP CONTAINER !!!",
            id(app_container),
        )

        async with app_container.build_child_container(
            scope=Scope.REQUEST,
        ) as request_container:
            print(
                "!!! MIDDLEWARE REQUEST CONTAINER !!!",
                id(request_container),
            )

            session = request_container.resolve(
                AsyncSession,
            )

            print(
                "!!! MIDDLEWARE SESSION !!!",
                id(session),
                id(session.bind),
            )
            await context.fastmcp_context.set_state(
                McpState.CONTAINER,
                request_container,
                serializable=False,
            )

            return await call_next(context)
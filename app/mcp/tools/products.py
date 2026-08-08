from fastmcp import FastMCP, Context

from app.auth.current_user import CurrentUser
from app.enums.permission_code import PermissionCode
from app.enums.sort_direction import SortDirection
from app.mcp.dependencies import resolve
from app.mcp.schemas.product import GetProductRequest, ListProductsRequest
from app.schemas.product import Product, PaginatedProduct
from app.services import AuthService
from app.services.product import ProductsService


def register_product_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        description="Get product by its UUID.",
        tags = ["products"]
    )
    async def get_product(
            request: GetProductRequest,
            ctx: Context,
    ) -> Product:
        current_user = await resolve(ctx, CurrentUser)

        authorization_service = await resolve(
            ctx,
            AuthService,
        )

        await authorization_service.require_permission(
            current_user,
            PermissionCode.PRODUCTS_READ,
        )
        products_service = await resolve(
            ctx,
            ProductsService,
        )
        instance = await products_service.require(request.product_id)

        return Product.model_validate(instance)

    @mcp.tool(
        description="Returns a paginated list of products available in the warehouse. "
                    "Supports sorting and pagination. "
                    "Use this tool when the user asks to browse or list products.",
        tags=["products"]
    )
    async def list_products(
            request: ListProductsRequest,
            ctx: Context,
            # authorization_service: AuthorizationService = FromDI(AuthorizationService),
    ) -> PaginatedProduct:
        # actor = SystemActor.read_only()
        #
        # await authorization_service.require_permission(
        #     actor,
        #     PermissionCode.PRODUCTS_READ,
        # )

        products_service = await resolve(
            ctx,
            ProductsService,
        )
        print("\n========== INSIDE MCP TOOL ==========")
        print("products_service:", id(products_service))
        print("session:", id(products_service.session))
        print("session.bind:", id(products_service.session.bind))

        result = await products_service.list()

        print(
            "TOOL SERVICE PRODUCTS:",
            [str(x.id) for x in result],
        )
        prod, total = await products_service.list_products_with_files(
            order_by=[
                (
                    request.sort.value,
                    request.direction is SortDirection.DESC,
                ),
            ],
            limit=request.limit,
            offset=request.offset,
        )
        return PaginatedProduct(
            items=[Product.model_validate(x) for x in prod],
            total=total,
            limit=request.limit,
            offset=request.offset,
        )

# uv run -m app.mcp.server #--transport http
# uv run -m playground.mcp_client
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py --format fastmcp
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py --format mcp
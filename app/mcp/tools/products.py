from uuid import UUID

from fastmcp import FastMCP, Context
from modern_di import Scope
from modern_di_fastapi import FromDI

from app.enums.sort_direction import SortDirection
from app.mcp.dependencies import resolve
from app.mcp.enums.mcp_state import McpState
from app.mcp.schemas.product import GetProductRequest, ListProductsRequest

from app.schemas.product import Product, PaginatedProduct
from app.services.product import ProductsService


def register_product_tools(mcp: FastMCP) -> None:

    # @mcp.tool(
    #     description="Get product by its UUID."
    # )
    # async def get_product(
    #         request: GetProductRequest,
    #         products_service: ProductsService = FromDI(ProductsService),
    #         # authorization_service: AuthorizationService = FromDI(AuthorizationService),
    # ) -> Product:
    #     # actor = SystemActor.read_only()
    #     #
    #     # await authorization_service.require_permission(
    #     #     actor,
    #     #     PermissionCode.PRODUCTS_READ,
    #     # )
    #
    #     instance = await products_service.require(request.product_id)
    #
    #     return Product.model_validate(instance)

    @mcp.tool(
        description="Returns a paginated list of products available in the warehouse. "
                    "Supports sorting and pagination. "
                    "Use this tool when the user asks to browse or list products."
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

# uv run -m app.mcp.server
# uv run -m playground.mcp_client

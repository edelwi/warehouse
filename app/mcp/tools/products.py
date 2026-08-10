from fastmcp import FastMCP, Context
from fastmcp.server.auth import AccessToken
from fastmcp.server.dependencies import CurrentAccessToken

from app.auth.current_user import CurrentUser
from app.enums.permission_code import PermissionCode
from app.enums.sort_direction import SortDirection
from app.exceptions.auth import ExpiredTokenError
from app.mcp.dependencies import resolve, require_mcp_permission, get_mcp_current_user
from app.mcp.schemas.product import GetProductRequest, ListProductsRequest, CreateProductRequest
from app.mcp.tools import confirm_dangerous_operation
from app.schemas.product import Product, PaginatedProduct, ProductCreate
from app.services.product import ProductsService


def register_product_tools(mcp: FastMCP) -> None:

    @mcp.tool(description="Get product by its UUID.", tags=["products"])
    async def get_product(
        request: GetProductRequest,
        ctx: Context,
        token: AccessToken = CurrentAccessToken(),
    ) -> Product:

        await require_mcp_permission(
            ctx,
            token,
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
        tags=["products"],
    )
    async def list_products(
        request: ListProductsRequest,
        ctx: Context,
        token: AccessToken = CurrentAccessToken(),
    ) -> PaginatedProduct:
        _ = await require_mcp_permission(
            ctx,
            token,
            PermissionCode.PRODUCTS_READ,
        )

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

    @mcp.tool(description="Create product.", tags=["products"])
    async def create_product(
            request: CreateProductRequest,
            ctx: Context,
            token: AccessToken = CurrentAccessToken(),
    ) -> Product:
        current_user = await require_mcp_permission(
            ctx,
            token,
            PermissionCode.PRODUCTS_CREATE,
        )

        products_service = await resolve(
            ctx,
            ProductsService,
        )
        instance = await products_service.create_product(
            data=ProductCreate(**request.model_dump()),
            created_by=current_user.id)
        return Product.model_validate(instance)

    @mcp.tool(description="Delete product by its UUID.", tags=["products"])
    async def delete_product(
            request: GetProductRequest,
            ctx: Context,
            token: AccessToken = CurrentAccessToken(),
    ) -> Product:
        current_user = await require_mcp_permission(
            ctx,
            token,
            PermissionCode.PRODUCTS_DELETE,
        )
        confirmed = await confirm_dangerous_operation(
            ctx,
            message=(
                f"Delete product {request.product_id}? "
                "This operation cannot be undone."
            ),
        )

        if not confirmed:
            raise ValueError("Product deletion was not confirmed.")

        products_service = await resolve(
            ctx,
            ProductsService,
        )
        instance = await products_service.delete_product(
            product_id=request.product_id,
            created_by=current_user.id
        )
        return Product.model_validate(instance)

# uv run -m app.mcp.server #--transport http
# uv run -m playground.mcp_client
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py --format fastmcp
# PYTHONPATH=/code uv run fastmcp inspect app/mcp/server.py --format mcp

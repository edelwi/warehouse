from fastmcp import Context


async def confirm_dangerous_operation(
    ctx: Context,
    *,
    message: str,
) -> bool:
    result = await ctx.elicit(
        message,
        response_type=bool,
        response_title="Confirm operation",
        response_description="This operation cannot be undone.",
    )

    if result.action != "accept":
        return False

    return result.data
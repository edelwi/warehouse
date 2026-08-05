import asyncio

from fastmcp import Client

from app.mcp.server import mcp

async def main() -> None:
    async with Client(mcp) as client:
        tools = await client.list_tools()

        print(tools)

        result = await client.call_tool(
            "get_warehouse_info"
        )
        print("*"*25)
        print(result)
        result = await client.call_tool(
            "list_products",
            {
                "request": {
                    "limit": 10,
                    "offset": 0,
                }
            },
        )
        print("*" * 25)
        print(result)

if __name__ == '__main__':
    asyncio.run(main())
from contextlib import asynccontextmanager

from fastmcp import FastMCP

import app.mcp.container as mcp_container

print("module:", mcp_container)
print("function:", mcp_container.build_mcp_container)

# @asynccontextmanager
# async def lifespan(server: FastMCP):
#     print("called:", mcp_container.build_mcp_container)
#     container = mcp_container.build_mcp_container()
#     print("MCP container:", id(container))
#     async with container:
#         yield {
#             "container": container,
#         }

def create_lifespan(container):
    @asynccontextmanager
    async def lifespan(server: FastMCP):
        print("\n========== LIFESPAN CONTAINER ==========")
        print("container:", id(container))

        async with container:
            yield {
                "container": container,
            }

    return lifespan
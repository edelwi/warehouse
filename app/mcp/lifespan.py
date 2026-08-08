from contextlib import asynccontextmanager

from fastmcp import FastMCP




def create_lifespan(container):
    @asynccontextmanager
    async def lifespan(server: FastMCP):

        async with container:
            yield {
                "container": container,
            }

    return lifespan
from contextlib import asynccontextmanager

from fastmcp import FastMCP


from app.notifications import build_container


@asynccontextmanager
async def lifespan(server: FastMCP):

    async with build_container() as container:
        yield {
            "container": container,
        }

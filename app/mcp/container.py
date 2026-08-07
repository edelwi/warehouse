import modern_di

from app import ioc


class MCPDependencies(ioc.Dependencies):
    ...


def build_mcp_container() -> modern_di.Container:
    return modern_di.Container(
        groups=[MCPDependencies],
        validate=True,
    )
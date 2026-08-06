# Warehouse MCP Overview

## Purpose

The Warehouse MCP server exposes the application's capabilities through the Model Context Protocol (MCP), allowing 
AI agents to interact with the Warehouse system using the same application services as the REST API.

The MCP layer is intentionally thin. It acts as an additional transport and must not contain business logic.

---

## Design Principles

* **Transport-agnostic business logic** — all business rules are implemented in application services.
* **Thin tools** — MCP tools validate input, resolve dependencies, invoke services, and return structured results.
* **Shared service layer** — REST API, background workers, and MCP use the same services.
* **Dependency Injection** — all dependencies are resolved through `modern-di`.
* **Request isolation** — every MCP tool execution runs inside its own `REQUEST` scope.

---

## Architecture

```text
            AI Client
                 │
                 ▼
           FastMCP Server
                 │
            Middleware
                 │
        REQUEST DI Scope
                 │
                 ▼
         Application Services
                 │
                 ▼
 Repositories / Messaging / Storage
```

The MCP server is another transport alongside the REST API. It does not implement separate business workflows.

---

## Lifecycle

### Application startup

During server startup:

* the application DI container is created;
* the `APP` scope is initialized;
* shared resources (database engine, configuration, etc.) are prepared.

### Tool execution

For every MCP tool invocation:

1. middleware creates a new `REQUEST` scope;
2. the request container is stored in the FastMCP context;
3. the tool resolves required services from the request container;
4. the request scope is disposed after execution.

This lifecycle matches the request model used by the HTTP API.

---

## Dependency Injection

The MCP server uses the same `modern-di` container as the rest of the application.

Tools never construct services manually.

Typical flow:

```text
Tool
    ↓
resolve(ProductsService)
    ↓
ProductsService
    ↓
Repository
```

This keeps tools small and ensures all transports share identical business behavior.

---

## Tool Guidelines

A tool should:

* accept validated input models;
* provide clear descriptions for AI models;
* resolve services from the DI container;
* delegate all business logic to application services;
* return structured Pydantic models.

A tool should **not**:

* contain business rules;
* access the database directly;
* duplicate service logic;
* implement authorization rules inline (these belong in middleware or dedicated infrastructure components).

---

## Tool Organization

Tools are grouped by functional area.

Example structure:

```text
app/mcp/
├── server.py
├── lifespan.py
├── middleware.py
├── state.py
├── tools/
│   ├── system.py
│   ├── products.py
│   ├── inventory.py
│   ├── stock.py
│   └── ...
```

Each tool should be tagged appropriately (for example: `products`, `inventory`, `stock`, `analytics`).

---

## Testing Strategy

Business logic is tested through existing service tests.

The MCP layer is verified using integration tests that exercise the complete execution pipeline:

```text
Client
    ↓
FastMCP
    ↓
Middleware
    ↓
DI
    ↓
Application Service
    ↓
Database
```

HTTP transport is tested separately where transport-specific behavior (authentication, networking, serialization) 
needs to be verified.

---

## Future Work

Planned improvements include:

* HTTP transport support;
* authentication and authorization;
* inventory analytics tools;
* stock movement tools;
* event inspection tools;
* AI-oriented aggregation and reporting tools.

                         pytest
                           │
                           ▼
                    ┌───────────────┐
                    │ db_session    │
                    │ AsyncSession   │
                    │ + test tx     │
                    └───────┬───────┘
                            │
                            │ expected_session
                            ▼
              ┌─────────────────────────────┐
              │ build_test_mcp_container()  │
              │                             │
              │ TestDependencies             │
              │ ─────────────────────────── │
              │ session       REQUEST       │
              │ logs_service  REQUEST       │
              │ outbox_service REQUEST      │
              │ products_service REQUEST     │
              └──────────────┬──────────────┘
                             │
                             │ mcp_container
                             ▼
                    ┌─────────────────┐
                    │ app fixture     │
                    │                 │
                    │ create_mcp()    │
                    │      │          │
                    │      ▼          │
                    │ FastMCP         │
                    │      │          │
                    │      ▼          │
                    │ build_app()     │
                    └──────┬──────────┘
                           │
              ┌────────────┴────────────┐
              │                         │
              ▼                         ▼
       FastAPI DI                  MCP DI
       production                  test-specific
       container                   container
              │                         │
              │                         │
              ▼                         ▼
        API routes                 MCP tools
              │                         │
              ▼                         ▼
       AuthService                ProductsService
       UsersService               LogsService
       ...                        OutboxService
              │                         │
              ▼                         ▼
        production               expected_session
        session provider              │
                                      │
                                      ▼
                               ┌──────────────┐
                               │ db_session   │
                               │ из pytest    │
                               └──────────────┘

DI

                         TEST DATABASE
                              │
                         db_session
                              │
                ┌─────────────┴─────────────┐
                │                           │
                ▼                           ▼
       FastAPI DI graph              MCP test DI graph
       (production graph)            (test adapter)
                │                           │
                ▼                           ▼
        database_engine              session
                │                           │
                ▼                           │
          session factory                  │
                │                           │
                ▼                           │
        request session                    │
                │                           │
                ▼                           │
          API services                     │
                                            │
                                            ▼
                                      MCP services
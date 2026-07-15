# FastAPI SQLAlchemy 2 template (based on https://github.com/modern-python/fastapi-sqlalchemy-template)

### Description
Production-ready dockerized async REST API on FastAPI with SQLAlchemy and PostgreSQL with users, roles, permissions and 
authentication/authorization.


## Key Features
- tests on `pytest` with automatic rollback after each test case
- IOC (Inversion of Control) container built on [modern-di](https://github.com/modern-python/modern-di/)
- Observability tools integration built on [lite-bootstrap](https://github.com/modern-python/lite-bootstrap/)
- Linting and formatting using `ruff` and `ty`
- `Alembic` for DB migrations

You can clone this project or use [this template](https://github.com/modern-python/modern-python-template) for fast [micro]service creation from scratch.

### After `git clone` run
```bash
just --list
```

## 📝 [License](LICENSE)

## Part of `modern-python`

Browse the full list of templates and libraries in
[`modern-python`](https://github.com/modern-python) — see the org profile for the categorized index.

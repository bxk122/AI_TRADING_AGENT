# AITradingAgent FastAPI Skeleton

Industry-standard FastAPI layout with clear separation of routing, configuration, business logic, and tests.

## Project structure

```text
AITradingAgent/
├── app/
│   ├── api/
│   │   ├── dependencies.py
│   │   └── v1/
│   │       ├── api.py
│   │       └── endpoints/
│   │           └── health.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
│   └── api/
│       └── test_health.py
├── .env.example
└── pyproject.toml
```

## Why this structure

- `app/main.py`: application factory and global middleware setup.
- `app/api/v1`: versioned routes so future breaking API changes can live in `v2` without chaos.
- `app/api/dependencies.py`: shared dependency injection hooks.
- `app/core/config.py`: centralized settings from environment variables.
- `app/services`: business logic, keeps route handlers thin.
- `app/schemas`: Pydantic request/response contracts.
- `app/models`: persistence models (SQLAlchemy or other ORM/data models).
- `app/db`: database session and repository wiring.
- `tests`: mirrors runtime code shape for scalable test organization.

## Run

```bash
uv sync
uv run uvicorn app.main:app --reload
```

Health endpoint:

```text
GET /api/v1/health
```

Environment variables in `.env` should use the `APP_` prefix (for example `APP_DEBUG=true`).

# Backend

FastAPI + SQLAlchemy (async, SQLite) + aioboto3 (S3 for article HTML) + scikit-learn model for answer classification.

## Architecture

```
routers/    HTTP layer: request validation, auth checks, error -> status mapping
services/   business logic: register, user progress, articles, public content
repos/      data access: database repos (SQLAlchemy), JWT repo, S3 client
models/     SQLAlchemy table definitions
domain/     pydantic request/response schemas
ml/         answer classifier wrapper
crypto/     password hashing
config/     settings (DB, S3, JWT, listen addr)
errors/     custom exceptions, raised in services/repos, mapped to HTTP in routers
initial/    app lifespan (engine, session factory, S3 session, JWT repo)
```

Request flow: `router -> service -> repo`. Routers never touch the DB directly;
services never touch HTTP. Repos open one session per request via FastAPI dependencies;
multi-write operations run in a single transaction (`Repo.transaction()`).

Auth: JWT in the `access_token` cookie. Public endpoints under `/api/public`,
account endpoints under `/api/account`, progress endpoints under `/api/progress`
(require a valid cookie).

## Database schema

```mermaid
erDiagram
    users ||--o{ user_progress : ""
    levels ||--o{ user_progress : ""
    roadmaps ||--|{ levels : ""

    users {
        int id PK
        text pass_hash
        varchar login
        int exp_point
        int age
        datetime created_at
    }

    roadmaps {
        int id PK
        varchar name
        varchar difficulty
    }

    levels {
        int id PK
        int rid FK
        int level_num
        varchar title
        text task
        text description
        int cost
        int reward
    }

    user_progress {
        int id PK
        int uid FK
        int lid FK
        varchar beat_status
    }

    articles {
        int id PK
        varchar html_path
        varchar content_type
        int time_of_reading_minutes
        varchar title
        datetime created_at
    }
```

Notes: `user_progress.beat_status` is `unlocked | attempted | passed`;
`roadmaps.difficulty` is `beginners | easy | medium | hard`;
`user_progress.uid -> users.id`, `user_progress.lid -> levels.id`,
`levels.rid -> roadmaps.id` (all `ON DELETE CASCADE`).
Article bodies are stored as HTML in S3, not in the DB.

## Run

```bash
venv/bin/python src/main.py
```

## API documentation

See [API.md](API.md) for HTTP endpoints, request/response schemas and auth.

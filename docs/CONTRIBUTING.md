# Contributing

```sh
pip install -r requirements/dev.txt
ruff check . && ruff format --check . && mypy .
pytest -q
```

- Use Conventional Commits (`feat:`, `fix:`, `perf:`, `chore:`, `docs:`).
- CI must pass: ruff, ruff format, mypy, pytest, Docker build.

## Database migrations

Schema changes go through Alembic. After editing `database/models.py`:

```sh
alembic -c migrations/alembic.ini revision --autogenerate -m "describe change"
```

Review the generated file in `migrations/versions/`; `tests/test_migrations.py` fails if models and migrations diverge. Migrations are applied automatically on bot start.

# Contributing

```sh
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest -q
```

- Use Conventional Commits (`feat:`, `fix:`, `perf:`, `chore:`, `docs:`).
- CI must pass: ruff, ruff format, pytest, Docker build.

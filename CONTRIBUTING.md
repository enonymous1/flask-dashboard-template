# Contributing

Thanks for your interest in __PROJECT_NAME__.

## Development setup

PowerShell (Windows), one command per line:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python scripts/seed_demo.py
python run_app.py
```

## Before opening a pull request

Run the full gate (lint and tests, not just one of them):

```powershell
ruff check --no-cache .
python -m pytest -q
```

- Add or update tests for behavior changes.
- Keep demo/seed data fictional; never commit real data, a
  database file, or a `.env` file.
- Note user-visible changes under `## Unreleased` in
  [CHANGELOG.md](CHANGELOG.md).
- If you change a workflow or action version, update
  [docs/workflows.md](docs/workflows.md) to match.

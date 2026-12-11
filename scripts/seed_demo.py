"""Seed fictional demo users/items into the local database.

    python scripts/seed_demo.py

Demo credentials are documented in the README as demo-only. This
refuses to run when FLASK_ENV=production.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dashboard import create_app  # noqa: E402
from dashboard.seed import seed_demo  # noqa: E402


def main() -> int:
    app = create_app()
    try:
        seed_demo(app)
    except RuntimeError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Demo data seeded (fictional users and items).")
    print("Demo logins are documented in the README (demo-only).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the dashboard locally.

    python run_app.py

Listens on 127.0.0.1:5000 by default (override with PORT); if that
port is taken, the next free port is used and logged. Seed fictional
demo users first with ``python scripts/seed_demo.py``. This is the
development server; see README/SECURITY.md for production notes.
"""

from dashboard.__main__ import main

if __name__ == "__main__":
    main()

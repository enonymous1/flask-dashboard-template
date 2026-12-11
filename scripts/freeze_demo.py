"""Freeze the app into a static demo for GitHub Pages.

    python scripts/freeze_demo.py --out _site

Renders with a logged-in demo session against a throwaway seeded
database; forms are inert and reloading restores the demo.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dashboard.freeze import freeze_demo  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="_site", help="output directory")
    args = parser.parse_args()
    written = freeze_demo(args.out)
    for path in written:
        print(f"wrote {path}")
    print(f"Frozen demo ready in {args.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

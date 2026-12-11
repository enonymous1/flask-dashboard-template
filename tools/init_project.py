"""Initialize a new project from this template.

Replaces the placeholder tokens, resets the CHANGELOG, removes
TEMPLATE.md, and fails loudly if any placeholder token remains.

PowerShell (single line):
    python tools/init_project.py --name "My App" --description "What it does" --owner myuser --repo my-app
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Token names are built dynamically so this file itself contains no
# literal placeholder that would survive (or be mangled by) init.
TOKEN_NAMES = ["PROJECT_NAME", "PROJECT_DESCRIPTION", "GITHUB_OWNER", "REPO_NAME"]
TOKEN_RE = re.compile(r"__[A-Z][A-Z0-9_]*__")

SKIP_DIRS = {".git", "_site", "__pycache__", ".pytest_cache", ".ruff_cache",
             ".venv", "instance", "screenshots"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".db",
                 ".pyc", ".woff", ".woff2"}


def iter_text_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        yield path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="project display name")
    parser.add_argument("--description", required=True,
                        help="one-line project description")
    parser.add_argument("--owner", required=True, help="GitHub owner/user")
    parser.add_argument("--repo", required=True, help="GitHub repo name")
    parser.add_argument("--root", default=None,
                        help="project root (default: parent of tools/)")
    args = parser.parse_args()

    root = Path(args.root).resolve() if args.root else \
        Path(__file__).resolve().parent.parent

    values = {
        "PROJECT_NAME": args.name,
        "PROJECT_DESCRIPTION": args.description,
        "GITHUB_OWNER": args.owner,
        "REPO_NAME": args.repo,
    }
    replacements = {f"__{name}__": values[name] for name in TOKEN_NAMES}
    # The distribution name must stay a valid package name in the
    # template itself, so it uses a generic placeholder value that
    # init swaps for the real repo name.
    replacements['name = "dashboard-app"'] = f'name = "{args.repo}"'

    changed = 0
    for path in iter_text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        new_text = text
        for token, value in replacements.items():
            new_text = new_text.replace(token, value)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed += 1

    changelog = root / "CHANGELOG.md"
    changelog.write_text(
        "# Changelog\n\n"
        "All notable changes to this project are documented here.\n\n"
        "## Unreleased\n\n"
        f"- Initial project created from the Flask dashboard template"
        f" as {args.name}.\n",
        encoding="utf-8",
    )

    template_doc = root / "TEMPLATE.md"
    if template_doc.exists():
        template_doc.unlink()

    leftovers = []
    for path in iter_text_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for match in TOKEN_RE.findall(text):
            leftovers.append(f"{path.relative_to(root)}: {match}")
    if leftovers:
        print("ERROR: placeholder tokens remain after init:", file=sys.stderr)
        for leftover in leftovers:
            print(f"  {leftover}", file=sys.stderr)
        return 1

    print(f"Initialized {args.name} ({changed} files updated).")
    print("Next steps (PowerShell, single lines):")
    print("  python -m venv .venv")
    print(r"  .venv\Scripts\Activate.ps1")
    print('  pip install -e ".[dev]"')
    print("  python scripts/seed_demo.py")
    print("  python run_app.py")
    print("Then create the empty GitHub repo, push main, and set")
    print("Settings -> Pages -> Source: GitHub Actions.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Capture README screenshots with a headless Chromium/Chrome.

Writes the standard four-shot set of the frozen demo dashboard page
(screenshots/desktop-dark.png, desktop-light.png, mobile-dark.png,
mobile-light.png) plus screenshots/manifest.json recording the
commit the shots were taken at, so a stale screenshot is detectable
(page commit newer than the manifest commit).

Builds the frozen demo first if _site/ is absent (via
scripts/freeze_demo.py, so run this with the project venv active),
then serves _site/ on the next available port from a preferred one
and logs the actual URL. Dark shots use --force-dark-mode, which
flips prefers-color-scheme in headless Chrome; the theme picker
stays on Auto (half-circle icon), exactly as a dark-OS visitor
sees it. Light shots are the plain default.

Uses a locally installed Chrome/Chromium binary directly — no
Playwright or other dependency. If no browser is found, prints a
clear message and exits non-zero without touching existing shots.
Shots are captured to a temp directory and only moved into
screenshots/ once all four succeed.

Usage (single line, PowerShell-safe):
    python tools/capture_screenshots.py
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path

SHOTS = [
    ("desktop-dark", 1440, 900, "dark"),
    ("desktop-light", 1440, 900, "light"),
    ("mobile-dark", 390, 844, "dark"),
    ("mobile-light", 390, 844, "light"),
]
PREFERRED_PORT = 8772
PAGE = "dashboard.html"


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def find_browser() -> str | None:
    for name in ["google-chrome", "chromium", "chromium-browser", "chrome"]:
        found = shutil.which(name)
        if found:
            return found
    # Playwright's downloaded Chromium, if present.
    cache = Path.home() / ".cache" / "ms-playwright"
    if cache.is_dir():
        for pattern in [
            "chromium-*/chrome-linux*/chrome",
            "chromium-*/chrome-win*/chrome.exe",
            "chromium_headless_shell-*/**/headless_shell",
        ]:
            for candidate in sorted(cache.glob(pattern)):
                if candidate.is_file():
                    return str(candidate)
    # Common Windows install locations.
    for candidate in [
        Path(os.environ.get("ProgramFiles", ""))
        / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", ""))
        / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", ""))
        / "Google/Chrome/Application/chrome.exe",
    ]:
        if str(candidate) and candidate.is_file():
            return str(candidate)
    return None


def find_available_port(preferred: int, attempts: int = 10) -> int:
    """Next-available-port rule: the preferred port is a preference,
    not a demand. Probe upward; never kill whatever holds a port."""
    for port in range(preferred, preferred + attempts):
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise RuntimeError(
        f"no free port in {preferred}..{preferred + attempts - 1}"
    )


def git_commit(root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "unknown"


def ensure_frozen_demo(root: Path) -> Path:
    site_dir = root / "_site"
    if (site_dir / PAGE).exists():
        return site_dir
    print("capture_screenshots: _site/ absent, building frozen demo")
    result = subprocess.run(
        [
            sys.executable,
            str(root / "scripts" / "freeze_demo.py"),
            "--out",
            str(site_dir),
        ],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=300,
    )
    if result.returncode != 0 or not (site_dir / PAGE).exists():
        raise RuntimeError(
            "freeze_demo.py failed (is the project venv active?): "
            + (result.stderr.strip()[-500:] or result.stdout.strip()[-500:])
        )
    return site_dir


def capture(root: Path, browser: str) -> list[Path]:
    site_dir = ensure_frozen_demo(root)
    shots_dir = root / "screenshots"
    shots_dir.mkdir(exist_ok=True)

    port = find_available_port(PREFERRED_PORT)
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(site_dir)
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}/{PAGE}"
    print(f"capture_screenshots: serving {site_dir} at {url}")
    if port != PREFERRED_PORT:
        print(
            f"capture_screenshots: preferred port {PREFERRED_PORT} was "
            f"taken; using {port} instead"
        )
    written: list[Path] = []
    try:
        with tempfile.TemporaryDirectory() as tmp:
            staged: list[tuple[Path, Path]] = []
            for name, width, height, theme in SHOTS:
                out = Path(tmp) / f"{name}.png"
                command = [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    f"--window-size={width},{height}",
                    f"--screenshot={out}",
                    "--virtual-time-budget=5000",
                ]
                if theme == "dark":
                    command.append("--force-dark-mode")
                command.append(url)
                result = subprocess.run(
                    command, capture_output=True, text=True, timeout=120
                )
                if (
                    result.returncode != 0
                    or not out.exists()
                    or out.stat().st_size == 0
                ):
                    raise RuntimeError(
                        f"browser failed for {name}: "
                        f"{result.stderr.strip()[-500:]}"
                    )
                staged.append((out, shots_dir / f"{name}.png"))
                print(
                    f"capture_screenshots: captured {name}.png "
                    f"({width}x{height}, {theme})"
                )
            for staged_path, final_path in staged:
                shutil.move(str(staged_path), str(final_path))
                written.append(final_path)
    finally:
        server.shutdown()
        server.server_close()

    manifest = {
        "commit": git_commit(root),
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "source": (
            "frozen demo (scripts/freeze_demo.py), dashboard page, "
            "default slate palette; dark via --force-dark-mode "
            "(Auto theme, dark OS preference), light is the plain "
            "default"
        ),
        "shots": [
            {
                "file": f"{name}.png",
                "width": width,
                "height": height,
                "theme": theme,
            }
            for name, width, height, theme in SHOTS
        ],
    }
    (shots_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"capture_screenshots: manifest commit {manifest['commit']}")
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=repo_root())
    args = parser.parse_args(argv)
    browser = find_browser()
    if browser is None:
        print(
            "capture_screenshots: no Chrome/Chromium found on PATH, in "
            "the Playwright cache, or in the usual Windows locations. "
            "Install Chrome or Chromium, then re-run. Existing "
            "screenshots were left untouched.",
            file=sys.stderr,
        )
        return 1
    try:
        capture(args.root, browser)
    except RuntimeError as exc:
        print(f"capture_screenshots: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

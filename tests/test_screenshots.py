"""Guard the standard screenshot set: desktop/mobile x dark/light."""

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED = {
    "desktop-dark.png": (1440, 900, "dark"),
    "desktop-light.png": (1440, 900, "light"),
    "mobile-dark.png": (390, 844, "dark"),
    "mobile-light.png": (390, 844, "light"),
}
STALE = ["screenshots/desktop.png", "screenshots/mobile.png"]


def test_four_screenshots_exist_and_no_stale_pair():
    shots_dir = REPO_ROOT / "screenshots"
    for filename in EXPECTED:
        shot = shots_dir / filename
        assert shot.is_file() and shot.stat().st_size > 0, filename
    assert not (shots_dir / "desktop.png").exists()
    assert not (shots_dir / "mobile.png").exists()


def test_manifest_lists_exactly_the_four_shots():
    manifest = json.loads(
        (REPO_ROOT / "screenshots" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert manifest["commit"]
    assert manifest["captured_at"]
    assert manifest["source"]
    listed = {
        shot["file"]: (shot["width"], shot["height"], shot["theme"])
        for shot in manifest["shots"]
    }
    assert listed == EXPECTED


def test_readme_references_all_four_and_no_stale():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    for filename in EXPECTED:
        assert f"screenshots/{filename}" in readme, filename
    for stale in STALE:
        assert stale not in readme, stale
    # Dark/light table pairs at the standard widths.
    assert readme.count('width="480"') == 2
    assert readme.count('width="300"') == 2


def test_no_stale_screenshot_references_repo_wide():
    skip_dirs = {".git", "_site", "__pycache__", ".venv"}
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file() or skip_dirs.intersection(path.parts):
            continue
        if path.suffix not in {".md", ".py", ".json", ".yml", ".toml"}:
            continue
        if path == Path(__file__):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for stale in STALE:
            assert stale not in text, f"{stale} referenced in {path}"

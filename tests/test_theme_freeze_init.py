import re
import shutil
import subprocess
import sys
from pathlib import Path

from conftest import login

from dashboard.freeze import freeze_demo

REPO_ROOT = Path(__file__).resolve().parent.parent
TOKEN_RE = re.compile(r"__[A-Z][A-Z0-9_]*__")


def test_theme_picker_markup(client):
    login(client)
    page = client.get("/dashboard").get_data(as_text=True)
    assert '<meta name="color-scheme" content="light dark">' in page
    assert 'data-theme-mode' in page
    assert 'data-theme' in page
    assert 'id="theme-button"' in page
    assert 'aria-haspopup="menu"' in page
    assert page.count('role="menuitemradio"') == 8
    for choice in ("light", "dark", "auto"):
        assert f'data-theme-choice="{choice}"' in page
    for palette in ("slate", "ocean", "forest", "ember", "plum"):
        assert f'data-palette-choice="{palette}"' in page
    # Sun / moon / half-circle icons; never a monitor icon.
    assert "icon-sun" in page
    assert "icon-moon" in page
    assert "icon-half" in page
    assert "monitor" not in page.lower()


def test_freeze_demo_produces_static_site(tmp_path):
    out = tmp_path / "_site"
    written = freeze_demo(out)
    names = {path.name for path in written}
    assert {"index.html", "login.html", "dashboard.html",
            "users.html", "settings.html"} <= names
    assert (out / "static" / "css" / "app.css").exists()
    assert (out / "static" / "js" / "theme.js").exists()

    for page_name in names:
        html = (out / page_name).read_text(encoding="utf-8")
        assert "fictional data, changes are not saved" in html
        assert 'href="/static/' not in html
        assert 'src="/static/' not in html
        assert 'href="/dashboard"' not in html
        assert 'href="/users"' not in html
        assert 'href="/settings"' not in html
        assert 'href="/login"' not in html
    dashboard = (out / "dashboard.html").read_text(encoding="utf-8")
    assert 'href="static/css/app.css"' in dashboard
    assert 'href="users.html"' in dashboard
    # The frozen demo carries the full picker (mode + palette).
    assert 'data-palette="slate"' in dashboard
    assert dashboard.count('role="menuitemradio"') == 8
    assert 'data-palette-choice="plum"' in dashboard


def test_init_script_leaves_zero_tokens(tmp_path):
    copy_root = tmp_path / "copy"
    shutil.copytree(
        REPO_ROOT,
        copy_root,
        ignore=shutil.ignore_patterns(
            ".git", "_site", "__pycache__", ".pytest_cache",
            ".ruff_cache", "*.egg-info", "instance", "*.db",
        ),
    )
    result = subprocess.run(
        [
            sys.executable,
            str(copy_root / "tools" / "init_project.py"),
            "--name", "Example App",
            "--description", "An example dashboard.",
            "--owner", "example-owner",
            "--repo", "example-app",
            "--mode", "dark",
            "--palette", "ocean",
            "--root", str(copy_root),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert not (copy_root / "TEMPLATE.md").exists()
    readme = (copy_root / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# Example App\n")
    assert "An example dashboard." in readme
    assert ("https://github.com/example-owner/example-app/actions/"
            "workflows/ci.yml/badge.svg") in readme
    assert ("https://github.com/example-owner/example-app/actions/"
            "workflows/pages.yml/badge.svg") in readme
    assert "https://example-owner.github.io/example-app/" in readme
    # Theme defaults rewritten in both places, in sync.
    for rel in ("dashboard/templates/base.html",
                "dashboard/static/js/theme.js"):
        text = (copy_root / rel).read_text(encoding="utf-8")
        assert 'DEFAULT_MODE = "dark"' in text
        assert 'DEFAULT_PALETTE = "ocean"' in text
    assert 'name = "example-app"' in (
        copy_root / "pyproject.toml"
    ).read_text(encoding="utf-8")

    leftovers = []
    for path in copy_root.rglob("*"):
        if not path.is_file() or path.suffix.lower() in {
            ".png", ".jpg", ".jpeg", ".gif", ".ico",
        }:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if TOKEN_RE.search(text):
            leftovers.append(str(path.relative_to(copy_root)))
        # Template identity must not survive init (built dynamically
        # so init does not rewrite this assertion itself).
        template_slug = "enonymous1/" + "flask-dashboard" + "-template"
        if template_slug in text:
            leftovers.append(
                f"{path.relative_to(copy_root)}: template slug")
    assert leftovers == []


def test_init_script_rejects_invalid_theme_choices(tmp_path):
    for flag, value in (("--mode", "purple"), ("--palette", "neon")):
        result = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "tools" / "init_project.py"),
                "--name", "Example App",
                "--description", "An example dashboard.",
                "--owner", "example-owner",
                "--repo", "example-app",
                flag, value,
                "--root", str(tmp_path),
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
        assert "invalid choice" in result.stderr

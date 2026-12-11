"""Palette guards: canonical tokens, WCAG AA contrast, picker
markup, README identity, and theme-default constants.

The canonical core table below is shared verbatim with the static
Pages template; changing a value here means changing it there.
"""

import re
from pathlib import Path

from conftest import login

REPO_ROOT = Path(__file__).resolve().parent.parent
CSS = (REPO_ROOT / "dashboard" / "static" / "css" / "app.css").read_text(
    encoding="utf-8")
README = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

CORE_KEYS = ["bg", "surface", "text", "muted", "border", "accent",
             "on-accent", "scrollbar-thumb"]
CANONICAL = {
    "slate": {
        "light": "#ffffff #f6f7f9 #1a1d21 #5b6470 #d9dee5 #0b5cad #ffffff #b9c2cd",
        "dark": "#12161b #1b2129 #e8ecf1 #9aa7b5 #2c3540 #4da3e8 #0b1520 #3d4855",
    },
    "ocean": {
        "light": "#f7fbfc #e8f3f5 #12303a #3f6470 #c3dde3 #0e7490 #ffffff #9fc6cf",
        "dark": "#0a1a20 #12262e #e0f2f5 #93b8c2 #23434e #38bdf8 #08222e #2e5563",
    },
    "forest": {
        "light": "#f9fbf7 #edf4e8 #1d2e1a #4a6444 #cfdfc6 #2f7d32 #ffffff #aec7a4",
        "dark": "#101a10 #1a291a #e6f2e2 #a3bfa0 #2e452c #7bc96f #10240f #3d5c3a",
    },
    "ember": {
        "light": "#fffaf5 #fdf0e2 #38220f #75563a #ecd3b8 #b45309 #ffffff #dcb98f",
        "dark": "#1d130b #2a1d12 #f7ead9 #c9ab8a #4a3421 #f59e0b #2a1a05 #63472a",
    },
    "plum": {
        "light": "#fcf9fd #f3eaf7 #2e1a3a #644a75 #ddcbe8 #7e22ce #ffffff #c4a8d9",
        "dark": "#1a1024 #261838 #f1e8fa #bda3d4 #402a5c #c084fc #240f38 #553a75",
    },
}


def token_block(palette, mode):
    match = re.search(
        rf'html\[data-palette="{palette}"\]\[data-theme="{mode}"\] \{{(.*?)\}}',
        CSS, re.DOTALL)
    assert match, f"missing token block {palette}/{mode}"
    return dict(re.findall(r"--([\w-]+):\s*([^;]+);", match.group(1)))


def luminance(hex_color):
    def channel(value):
        value /= 255
        return value / 12.92 if value <= 0.03928 else (
            (value + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(int(hex_color[i:i + 2], 16)) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def test_canonical_palette_tokens():
    for palette, modes in CANONICAL.items():
        for mode, values in modes.items():
            block = token_block(palette, mode)
            expected = dict(zip(CORE_KEYS, values.split()))
            for key, value in expected.items():
                assert block[key] == value, f"{palette}/{mode} --{key}"
            assert f'color-scheme: {mode}' in re.search(
                rf'html\[data-palette="{palette}"\]'
                rf'\[data-theme="{mode}"\] \{{(.*?)\}}',
                CSS, re.DOTALL).group(1)


def test_palette_contrast_aa():
    pairs = [("text", "bg"), ("text", "surface"), ("muted", "bg"),
             ("muted", "surface"), ("on-accent", "accent"),
             ("sidebar-text", "sidebar-bg")]
    for palette in CANONICAL:
        for mode in ("light", "dark"):
            block = token_block(palette, mode)
            for fg, bg in pairs:
                ratio = contrast(block[fg], block[bg])
                assert ratio >= 4.5, (
                    f"{palette}/{mode} {fg} on {bg}: {ratio:.2f} < 4.5")


def test_picker_markup_groups_and_swatches(client):
    login(client)
    page = client.get("/dashboard").get_data(as_text=True)
    assert page.count('role="menuitemradio"') == 8
    assert ">Mode<" in page
    assert ">Palette<" in page
    for palette in CANONICAL:
        assert f'data-palette-choice="{palette}"' in page
    assert page.count("palette-swatches") == 5
    assert page.count("swatch-dot") == 15
    assert 'data-palette="slate"' in page


def test_readme_presents_as_finished_template():
    assert README.startswith("# flask-dashboard-template\n")
    assert "GitHub template for Flask dashboards: app factory, SQLite, role auth with CSRF, Light/Dark/Auto modes with five accessible color palettes, fictional seed, and a frozen GitHub Pages demo." in README
    assert "https://github.com/enonymous1/flask-dashboard-template/actions/workflows/ci.yml/badge.svg" in README
    assert "https://github.com/enonymous1/flask-dashboard-template/actions/workflows/pages.yml/badge.svg" in README
    assert "https://enonymous1.github.io/flask-dashboard-template/" in README
    assert "__GITHUB_OWNER__" not in README
    assert "__REPO_NAME__" not in README
    # Themes section: every palette with both accent hexes.
    assert "## Themes" in README
    for modes in CANONICAL.values():
        for values in modes.values():
            accent = dict(zip(CORE_KEYS, values.split()))["accent"]
            assert f"`{accent}`" in README


def test_theme_default_constants_in_sync():
    base = (REPO_ROOT / "dashboard" / "templates" / "base.html").read_text(
        encoding="utf-8")
    theme_js = (REPO_ROOT / "dashboard" / "static" / "js"
                / "theme.js").read_text(encoding="utf-8")
    for text in (base, theme_js):
        assert 'DEFAULT_MODE = "auto"' in text
        assert 'DEFAULT_PALETTE = "slate"' in text
        assert "dashboard-theme-palette" in text

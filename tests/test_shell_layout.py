"""App-shell layout guards.

The frozen-demo banner is injected above .layout in normal flow.
When .layout/.sidebar sized themselves to 100vh, total height was
banner + 100vh: the page scrolled and the sidebar user footer sat
below the fold by exactly the banner height. The shell contract:
body is a viewport-height flex column, the banner takes its
natural height, .layout fills the rest, and .content is the one
scrolling region. No hardcoded banner height anywhere.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CSS = (REPO_ROOT / "dashboard" / "static" / "css" / "app.css").read_text(
    encoding="utf-8")


def block(selector):
    """Declarations of the first rule with exactly this selector."""
    match = re.search(
        r"(?:^|\n)" + re.escape(selector) + r" \{([^}]*)\}", CSS)
    assert match, f"missing CSS rule {selector}"
    return match.group(1)


def test_body_is_viewport_height_flex_column():
    body = block("body")
    assert "display: flex" in body
    assert "flex-direction: column" in body
    assert "height: 100vh" in body  # fallback
    assert "height: 100dvh" in body


def test_layout_fills_remaining_height():
    layout = block(".layout")
    assert "flex: 1" in layout
    assert "min-height: 0" in layout
    assert "100vh" not in layout
    assert "100dvh" not in layout


def test_sidebar_not_viewport_sized():
    sidebar = block(".sidebar")
    assert "height: 100vh" not in sidebar
    assert "height: 100dvh" not in sidebar
    assert "min-height: 0" in sidebar


def test_banner_takes_natural_height():
    assert "flex: none" in block(".demo-banner")


def test_content_is_the_scrolling_region():
    content = block(".content")
    assert "flex: 1" in content
    assert "min-height: 0" in content
    assert "overflow-y: auto" in content
    main_column = block(".main-column")
    assert "min-height: 0" in main_column


def test_mobile_drawer_full_height_without_banner_offset():
    match = re.search(
        r"@media \(max-width: 860px\) \{(.*?)\n\}", CSS, re.DOTALL)
    assert match, "missing 860px media block"
    drawer = match.group(1)
    assert "position: fixed" in drawer
    assert "top: 0" in drawer
    assert "bottom: 0" in drawer
    assert "100vh" not in drawer
    assert "100dvh" not in drawer

"""AdminLTE-inspired shell guards: rail, skip links, breadcrumb,
user menu, grouped icon nav, stat icons, card/app footers."""

import re
from pathlib import Path

from tests.conftest import login

REPO_ROOT = Path(__file__).resolve().parent.parent
CSS = (REPO_ROOT / "dashboard/static/css/app.css").read_text(encoding="utf-8")
APP_JS = (REPO_ROOT / "dashboard/static/js/app.js").read_text(encoding="utf-8")
BASE = (REPO_ROOT / "dashboard/templates/base.html").read_text(encoding="utf-8")


def test_skip_links_and_targets(client):
    login(client)
    html = client.get("/dashboard").get_data(as_text=True)
    assert 'class="skip-link" href="#main-content"' in html
    assert "Skip to main content" in html
    assert 'class="skip-link" href="#main-nav"' in html
    assert "Skip to navigation" in html
    assert 'id="main-content" tabindex="-1"' in html
    assert 'id="main-nav"' in html
    assert ".skip-link:focus-visible" in CSS


def test_skip_link_on_login(client):
    html = client.get("/login").get_data(as_text=True)
    assert "Skip to main content" in html
    assert 'id="main-content" tabindex="-1"' in html


def test_breadcrumb_per_page(client):
    login(client)
    for path, title in [
        ("/dashboard", "Dashboard"),
        ("/users", "Users"),
        ("/settings", "Settings"),
    ]:
        html = client.get(path).get_data(as_text=True)
        assert 'aria-label="breadcrumb"' in html
        assert f"<h1>{title}</h1>" in html
        assert f'<li aria-current="page">{title}</li>' in html
        assert '<a href="/dashboard">Home</a>' in html


def test_user_menu_with_csrf_sign_out(client):
    login(client)
    html = client.get("/dashboard").get_data(as_text=True)
    assert 'id="user-menu-button"' in html
    assert 'aria-haspopup="menu"' in html
    assert 'role="menu"' in html
    assert html.count('role="menuitem"') == 2
    assert ">Settings</a>" in html
    # Sign out stays a CSRF POST form, now inside the menu.
    menu = html.split('id="user-menu-dropdown"', 1)[1]
    assert 'method="post" action="/logout"' in menu
    assert 'name="csrf_token"' in menu
    assert ">Sign out</button>" in menu
    assert "Admin User" in html
    assert ">AU<" in html  # initials avatar


def test_grouped_icon_nav_with_real_badge(client):
    login(client)
    html = client.get("/dashboard").get_data(as_text=True)
    assert ">Main</div>" in html
    assert ">Manage</div>" in html
    assert html.count('class="nav-icon"') == 3
    assert 'class="nav-label">Dashboard<' in html
    # Badge is the real seeded open-items count (3), not a fake number.
    assert 'class="nav-badge"' in html
    assert 'aria-label="3 open items"' in html


def test_sidebar_rail_contract():
    assert 'data-sidebar="expanded"' in BASE
    assert "dashboard-sidebar-collapsed" in BASE  # pre-paint restore
    assert "dashboard-sidebar-collapsed" in APP_JS  # persisted on toggle
    assert 'html[data-sidebar="collapsed"] .sidebar' in CSS
    assert "width: 64px" in CSS
    assert "prefers-reduced-motion" in CSS
    # Toggle is visible on desktop too (not display:none by default).
    toggle = re.search(r"\.sidebar-toggle \{([^}]*)\}", CSS)
    assert toggle and "display: none" not in toggle.group(1)


def test_stat_icons_card_and_app_footers(client):
    login(client)
    html = client.get("/dashboard").get_data(as_text=True)
    assert html.count('class="stat-icon"') == 4
    assert 'class="card-footer"' in html
    assert 'href="/dashboard#items">View all items</a>' in html
    assert "3 open of" in html
    assert 'class="app-footer"' in html
    assert "__PROJECT_NAME__ &middot; v0.1.0" in html


def test_freeze_contains_shell_and_no_broken_links(tmp_path):
    from dashboard.freeze import freeze_demo

    freeze_demo(tmp_path / "_site")
    html = (tmp_path / "_site" / "dashboard.html").read_text(encoding="utf-8")
    for marker in [
        "skip-link",
        "breadcrumb",
        "user-menu-button",
        "nav-badge",
        "card-footer",
        "app-footer",
        'href="dashboard.html#items"',
        'href="settings.html"',
        'action="#"',  # logout inert in demo
    ]:
        assert marker in html, marker
    assert 'href="/' not in html
    assert 'src="/' not in html

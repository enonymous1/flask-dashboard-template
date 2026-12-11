"""Freeze the app into a static GitHub Pages demo under ``_site/``.

Renders pages with the Flask test client using a logged-in demo
session against a throwaway seeded database, rewrites absolute
paths to relative ones, copies static assets, and injects a demo
banner plus a form-intercept script: forms are inert, a note is
shown, and reloading restores the seed view. All data is fictional.
"""

from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path

from . import create_app
from .seed import seed_demo

PAGES = {
    "/login": "login.html",
    "/dashboard": "dashboard.html",
    "/users": "users.html",
    "/settings": "settings.html",
}

DEMO_BANNER = (
    '<div class="demo-banner" role="note">Demo &mdash; fictional data, '
    "changes are not saved. Reloading restores the demo.</div>"
)

DEMO_SCRIPT = """<script>
document.addEventListener("submit", function (event) {
  event.preventDefault();
  var note = document.getElementById("demo-note");
  if (!note) {
    note = document.createElement("div");
    note.id = "demo-note";
    note.className = "demo-note";
    note.setAttribute("role", "status");
    document.body.appendChild(note);
  }
  note.textContent = "Demo only: changes are not saved.";
}, true);
</script>"""


def _rewrite(html: str) -> str:
    html = html.replace('href="/static/', 'href="static/')
    html = html.replace('src="/static/', 'src="static/')
    for route, filename in PAGES.items():
        html = html.replace(f'href="{route}"', f'href="{filename}"')
        html = html.replace(f'href="{route}#', f'href="{filename}#')
        html = html.replace(f'action="{route}"', f'action="{filename}"')
    # Logout and other POST-only actions have no static target.
    html = re.sub(r'action="/[a-z0-9/_-]*"', 'action="#"', html)
    html = html.replace('href="/"', 'href="index.html"')
    return html


def freeze_demo(out_dir: str | Path = "_site") -> list[Path]:
    out = Path(out_dir)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    with tempfile.TemporaryDirectory() as tmp:
        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "freeze-demo-only",
                "DATABASE": str(Path(tmp) / "demo.db"),
            }
        )
        seed_demo(app)
        client = app.test_client()
        # Capture the login page signed-out, then establish a
        # logged-in demo (admin) session plus a CSRF token.
        login_response = client.get("/login")
        if login_response.status_code != 200:
            raise RuntimeError(
                f"Freeze failed for /login: HTTP {login_response.status_code}"
            )
        with client.session_transaction() as session:
            from . import db

            with app.app_context():
                admin = db.get_user_by_username("admin")
            session["user_id"] = admin["id"]

        written: list[Path] = []
        for route, filename in PAGES.items():
            response = (
                login_response if route == "/login" else client.get(route)
            )
            if response.status_code != 200:
                raise RuntimeError(
                    f"Freeze failed for {route}: HTTP {response.status_code}"
                )
            html = _rewrite(response.get_data(as_text=True))
            html = re.sub(
                r"(<body[^>]*>)", r"\1" + DEMO_BANNER, html, count=1
            )
            html = html.replace("</body>", DEMO_SCRIPT + "</body>")
            target = out / filename
            target.write_text(html, encoding="utf-8")
            written.append(target)

        # Landing page is the dashboard.
        index = out / "index.html"
        index.write_text(
            (out / "dashboard.html").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        written.append(index)

    static_src = Path(__file__).parent / "static"
    shutil.copytree(static_src, out / "static")
    return written

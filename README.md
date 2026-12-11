# flask-dashboard-template

[![CI](https://github.com/enonymous1/flask-dashboard-template/actions/workflows/ci.yml/badge.svg)](https://github.com/enonymous1/flask-dashboard-template/actions/workflows/ci.yml)
[![Pages](https://github.com/enonymous1/flask-dashboard-template/actions/workflows/pages.yml/badge.svg)](https://github.com/enonymous1/flask-dashboard-template/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

GitHub template for Flask dashboards: app factory, SQLite, role auth with CSRF, Light/Dark/Auto modes with five accessible color palettes, fictional seed, and a frozen GitHub Pages demo.

Live demo: https://enonymous1.github.io/flask-dashboard-template/

A Flask + Jinja2 dashboard shell: session login with roles
(admin/user), SQLite via the stdlib, CSRF-protected forms, and an
AdminLTE-style sidebar/topbar/card shell in hand-written CSS (no
vendored framework, no CDN).

## What it looks like

| <img src="screenshots/desktop-dark.png" width="480" alt="Dashboard, dark mode — sidebar, stat cards, and items table"> | <img src="screenshots/desktop-light.png" width="480" alt="The same dashboard, light mode"> |
| --- | --- |

| <img src="screenshots/mobile-dark.png" width="300" alt="Dashboard on a phone, dark mode"> | <img src="screenshots/mobile-light.png" width="300" alt="Dashboard on a phone, light mode"> |
| --- | --- |

Captured from the real frozen demo (`scripts/freeze_demo.py`,
dashboard page) by `tools/capture_screenshots.py` — the standard
desktop/mobile × dark/light set. `screenshots/manifest.json`
records the commit they were taken at, so a stale shot is
detectable.

## Themes

The top-bar theme picker has two groups: **Mode**
(Light / Dark / Auto, where Auto follows the OS live) and
**Palette** — five color palettes, each with a light and a dark
variant, previewable live in the demo (the menu stays open while
you try them). A visitor's stored choice wins over the project
default.

| Palette | Light accent | Dark accent |
| --- | --- | --- |
| Slate (default) | `#0b5cad` | `#4da3e8` |
| Ocean | `#0e7490` | `#38bdf8` |
| Forest | `#2f7d32` | `#7bc96f` |
| Ember | `#b45309` | `#f59e0b` |
| Plum | `#7e22ce` | `#c084fc` |

Every palette/mode combination meets WCAG AA contrast
(≥ 4.5:1) for text, muted text, on-accent, and sidebar pairings —
guarded by computed-contrast tests, not eyeballed.

Choose the generated project's defaults at init time
(PowerShell, single line):

```powershell
python tools/init_project.py --name "My App" --description "What it does" --owner myuser --repo my-app --mode dark --palette ocean
```

`--mode` is `auto` (default), `light`, or `dark`; `--palette`
is `slate` (default), `ocean`, `forest`, `ember`, or `plum`.

## Shell

AdminLTE-style shell in hand-written CSS/JS (no vendored
framework, no CDN, inline SVG icons): grouped sidebar nav with
icons and a real open-items count badge, desktop collapse to an
icon rail (persisted, restored pre-paint; mobile keeps the
off-canvas drawer), skip links, breadcrumb content header,
header user menu (Settings / CSRF sign-out), stat cards with
icons, card-footer pattern, and a slim app footer. The shell
fits the viewport exactly with or without the frozen-demo
banner; content is the one scrolling region.

## Quick start

PowerShell (Windows), one command per line:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python scripts/seed_demo.py
python run_app.py
```

Bash:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/seed_demo.py
python run_app.py
```

The server prefers port 5000 (override with `PORT`); if it is taken,
the next free port is used and the actual URL is logged. It never
fails on a taken port and never kills whatever holds it.

### Demo accounts (demo-only)

Seeded only when you explicitly run `python scripts/seed_demo.py`
(or `flask --app dashboard seed-demo`). **Never use these in
production** — the seed command refuses to run when
`FLASK_ENV=production`.

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `demo-admin-password` | admin |
| `demo` | `demo-user-password` | user |

## Configuration

| Variable | Purpose |
| --- | --- |
| `FLASK_ENV` | Set to `production` for real deployments. |
| `SECRET_KEY` | Session signing key. **Required** in production (startup fails without it); development uses a loud-warning fallback. |
| `DATABASE_PATH` | SQLite file path (default `instance/dashboard.db`). |
| `PROJECT_NAME` | Display name override. |
| `PORT` | Preferred local port (default 5000, next free port wins). |

## Frozen GitHub Pages demo

```powershell
python scripts/freeze_demo.py --out _site
```

This renders the app with a logged-in demo session against a
throwaway seeded database into `_site/`: relative asset/link paths,
a "Demo — fictional data, changes are not saved" banner, inert
forms, and reload-restores behavior. The Pages workflow
(validate → build → deploy, separate jobs) publishes it; set
Settings → Pages → Source to **GitHub Actions**.

Refresh the README screenshots from that frozen demo (all four
shots plus the manifest, venv active):

```powershell
python tools/capture_screenshots.py
```

## Project layout

```text
dashboard/            Flask package (generic name; no rename on init)
  __init__.py         app factory, config, CSRF, current-user loading
  routes.py           login/logout, dashboard, users, settings
  auth.py             login_required / role_required decorators
  db.py               stdlib sqlite3 helpers + schema
  seed.py             fictional demo seed (refuses in production)
  freeze.py           static Pages demo renderer
  __main__.py         next-available-port dev server
  templates/          Jinja2 templates (base, login, dashboard, ...)
  static/             hand-written CSS/JS, favicon (no CDN)
scripts/              seed_demo.py, freeze_demo.py
tools/                init_project.py, capture_screenshots.py
tests/                auth, roles, CSRF, config, freeze, init, workflows
docs/workflows.md     every workflow/action: vendor, link, typical use
screenshots/          desktop/mobile x dark/light + manifest
```

## Tests

```powershell
ruff check --no-cache .
python -m pytest -q
```

## Production notes

Read [SECURITY.md](SECURITY.md) first: real `SECRET_KEY`, no demo
seed or demo credentials, HTTPS, backups, and a real WSGI server
behind a reverse proxy (not the Flask dev server).

## License

MIT — see [LICENSE](LICENSE).

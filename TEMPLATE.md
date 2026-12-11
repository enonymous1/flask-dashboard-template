# Using this template

This repo is a GitHub **template repository** for Flask + Jinja2
dashboard projects. It encodes the shared standards from the
existing sites/apps so a new project starts aligned instead of
re-deriving them.

## Create a new project

1. On GitHub, click **Use this template** and create the new repo
   (or extract the push zip into a fresh directory).
2. Run the init script to replace placeholders, reset the
   CHANGELOG, and remove this file. PowerShell, single line:

   ```powershell
   python tools/init_project.py --name "My App" --description "What it does" --owner myuser --repo my-app
   ```

   Init fails loudly if any placeholder token remains. The Python
   package stays named `dashboard` on purpose, so imports never
   need renaming; the distribution name in `pyproject.toml` is
   swapped to your repo name.
3. Install, seed the fictional demo, and run it:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -e ".[dev]"
   python scripts/seed_demo.py
   python run_app.py
   ```
4. Run the gates before the first push:

   ```powershell
   ruff check --no-cache .
   python -m pytest -q
   ```
5. Push `main`, then set Settings → Pages → Source to
   **GitHub Actions** so the frozen demo deploys.
6. Replace the screenshots in `screenshots/` with real captures of
   your app — the standard set is desktop 1440x900 + mobile
   390x844, each in dark and light, with `screenshots/manifest.json`
   recording the commit they were taken at. One command (venv
   active) captures all four from the frozen demo:

   ```powershell
   python tools/capture_screenshots.py
   ```
7. Delete `tools/init_project.py` once initialized (optional).

## What is intentionally not in the template

- Analytics IDs, Sheets/Apps Script backends, data watchers.
- Brand assets or real data of any kind — seed data is fictional.
- A release workflow (add one only if the project is versioned).
- Vendored AdminLTE/Bootstrap or CDN links — the shell is
  hand-written CSS so the app works offline.

## Sync checklist vs the static Pages template

These pieces are shared with `static-pages-template` and exist in
both repos (GitHub templates cannot inherit). When one changes,
mirror it in the other:

- [ ] Theme picker: single top-bar icon button, no visible text;
      sun = Light, moon = Dark, half-circle = Auto; dropdown with
      icon + text label, checkmark + highlight on the active mode,
      `menuitemradio` semantics, ArrowUp/ArrowDown/Home/End/Escape/
      outside-click; Auto default following the OS live; stored
      localStorage value is the mode; pre-paint head script sets
      `data-theme-mode` + `data-theme` (no flash);
      `<meta name="color-scheme" content="light dark">`.
- [ ] Thin themed scrollbars with a stable gutter, site-wide.
- [ ] Pages workflow split validate → build → deploy as separate
      jobs; action versions paired (checkout, setup-python,
      configure-pages, upload-pages-artifact + deploy-pages).
- [ ] CI workflow running ruff + pytest.
- [ ] Dependabot grouped monthly (github-actions; pip here because
      this template has real dependencies).
- [ ] `docs/workflows.md` listing every workflow/action with
      vendor, link, and typical usage.
- [ ] README badges and the standard screenshot set
      (desktop 1440x900 + mobile 390x844, each dark and light,
      shown as dark/light table pairs) with
      `screenshots/manifest.json` recording the capture commit.
- [ ] CHANGELOG, SECURITY, CONTRIBUTING, MIT LICENSE, .gitignore.
- [ ] Placeholder tokens and the init-script contract
      (replace, reset CHANGELOG, remove TEMPLATE.md, fail on
      leftovers).

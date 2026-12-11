# Using this template

This repo is a GitHub **template repository** for Flask + Jinja2
dashboard projects. It encodes the shared standards from the
existing sites/apps so a new project starts aligned instead of
re-deriving them.

## Create a new project

1. On GitHub, click **Use this template** and create the new repo
   (or extract the push zip into a fresh directory).
2. Run the init script to replace placeholders and the template's
   own README identity (heading, description, badge/demo URLs),
   set the default theme mode/palette, reset the CHANGELOG, and
   remove this file. PowerShell, single line:

   ```powershell
   python tools/init_project.py --name "My App" --description "What it does" --owner myuser --repo my-app --mode dark --palette ocean
   ```

   `--mode` is `auto` (default), `light`, or `dark`; `--palette`
   is `slate` (default), `ocean`, `forest`, `ember`, or `plum` —
   five palettes, each with light and dark variants, previewable
   live from the top-bar theme picker in the demo. A visitor's
   stored choice wins over these defaults. Init fails loudly if
   any placeholder token or piece of template identity remains.
   The Python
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

The AdminLTE-inspired shell features (icon-rail sidebar collapse,
skip links, breadcrumb content header, header user menu, grouped
icon nav with badge, stat-card icons, card/app footers) are
**Flask-template-only** — they are not shared with the static
Pages template and do not belong on the sync checklist below.

## Sync checklist vs the static Pages template

These pieces are shared with `static-pages-template` and exist in
both repos (GitHub templates cannot inherit). When one changes,
mirror it in the other:

- [ ] Theme picker: single top-bar icon button, no visible text;
      sun = Light, moon = Dark, half-circle = Auto; dropdown with
      two labelled `menuitemradio` groups — Mode (Light/Dark/Auto,
      icon + text) and Palette (Slate/Ocean/Forest/Ember/Plum with
      bg/surface/accent swatches for the resolved theme) —
      checkmark + highlight on the active item in each group,
      ArrowUp/ArrowDown/Home/End/Escape/outside-click; palette
      picks keep the menu open for live preview; Auto default
      following the OS live; stored localStorage values are the
      mode and palette (same key prefix, `-palette` suffix);
      pre-paint head script sets `data-theme-mode` + `data-theme`
      + `data-palette` (no flash);
      `<meta name="color-scheme" content="light dark">`.
- [ ] Palette table: the same five palettes × light/dark core
      tokens (bg/surface/text/muted/border/accent/on-accent/
      scrollbar-thumb) verbatim in both templates, WCAG AA
      (≥ 4.5:1) pairings guarded by computed-contrast tests;
      `DEFAULT_MODE`/`DEFAULT_PALETTE` constants in sync between
      pre-paint script and picker JS; init `--mode`/`--palette`
      flags rewriting them.
- [ ] Thin themed scrollbars with a stable gutter, site-wide.
- [ ] Pages workflow split validate → build → deploy as separate
      jobs; action versions paired (checkout, setup-python,
      configure-pages, upload-pages-artifact + deploy-pages).
- [ ] CI workflow running ruff + pytest.
- [ ] Dependabot grouped monthly (github-actions; pip here because
      this template has real dependencies).
- [ ] `docs/workflows.md` listing every workflow/action with
      vendor, link, and typical usage.
- [ ] README presents as the finished template (real heading,
      description, badge and live-demo URLs — never placeholder
      tokens in badge URLs) and shows the standard screenshot set
      (desktop 1440x900 + mobile 390x844, each dark and light,
      shown as dark/light table pairs) with
      `screenshots/manifest.json` recording the capture commit.
- [ ] CHANGELOG, SECURITY, CONTRIBUTING, MIT LICENSE, .gitignore.
- [ ] Placeholder tokens and the init-script contract
      (replace tokens + template identity, set theme defaults,
      reset CHANGELOG, remove TEMPLATE.md, fail on leftovers).

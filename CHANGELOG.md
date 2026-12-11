# Changelog

All notable changes to this project are documented here.

## Unreleased

- AdminLTE-v4-inspired shell set (hand-written CSS/JS, no
  AdminLTE/Bootstrap import): desktop sidebar collapse to a
  persisted icon rail (mobile keeps the off-canvas drawer),
  skip links, breadcrumb content header, header user menu with
  initials avatar (Settings / CSRF sign-out), grouped icon nav
  with a real open-items count badge, stat-card icons,
  card-footer pattern, and a slim pinned app footer. Guarded by
  `tests/test_adminlte_shell.py`.
- App-shell height fix: the frozen-demo banner pushed the shell
  down by its own height (`.layout`/`.sidebar` were `100vh`), so
  the page scrolled and the sidebar user footer sat below the
  fold. The body is now a viewport-height (`100dvh`) flex column,
  the banner takes its natural height, the layout fills the rest,
  and the content region scrolls internally — the footer is
  visible at first paint with or without the banner, desktop and
  mobile. Guarded by `tests/test_shell_layout.py`.
- README presents as the finished template: real heading,
  description, CI/Pages badges, and live-demo link instead of
  placeholder tokens (which rendered as broken badge images on
  GitHub). `tools/init_project.py` now also swaps that template
  identity for the new project's and fails if any of it survives.
- Five accessible color palettes (Slate, Ocean, Forest, Ember,
  Plum), each with light and dark variants: the theme picker
  gained a Palette group with swatches next to Mode
  (Light/Dark/Auto), previewable live in the demo, stored per
  visitor, WCAG AA pairings guarded by computed-contrast tests.
  Init gains `--mode`/`--palette` to choose the generated
  project's defaults. Default Slate adopts the canonical palette
  shared with the static Pages template (slightly different from
  the previous slate-ish values).
- README now shows the standard desktop/mobile × dark/light
  screenshot set (dark/light table pairs) instead of a single
  dark pair, and a new `tools/capture_screenshots.py` captures
  all four from the frozen demo in one run, writing
  `screenshots/manifest.json` with the capture commit.
- Mobile layout fix spotted in the new screenshots: at phone
  width the items table clipped its right-hand columns inside
  the scroll container and stat cards stacked one tall column.
  Table cells now wrap with tighter padding under 640px so all
  columns stay visible, and stat cards pair up two-across.

## 0.1.0

- Initial Flask dashboard template: app factory, session login with
  admin/user roles, CSRF-protected forms, SQLite via stdlib,
  fictional demo seed (refuses in production), AdminLTE-style shell
  in hand-written CSS, Light/Dark/Auto theme picker, thin themed
  scrollbars, next-available-port dev server, frozen GitHub Pages
  demo, split validate/build/deploy Pages workflow, CI with
  ruff + pytest, grouped-monthly Dependabot, and an init script
  that replaces placeholders and fails on leftovers.

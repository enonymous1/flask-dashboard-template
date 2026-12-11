# Changelog

All notable changes to this project are documented here.

## Unreleased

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

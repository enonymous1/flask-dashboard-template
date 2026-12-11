# Security

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub's private
vulnerability reporting (Security tab → Report a vulnerability)
rather than opening a public issue.

## Production guardrails

This template ships a demo. Before any real deployment:

- **Set a real `SECRET_KEY`.** With `FLASK_ENV=production` the app
  refuses to start without one. Never deploy with the development
  fallback key.
- **Never seed demo data in production.** The seed command refuses
  to run when `FLASK_ENV=production`, and the documented demo
  credentials (`admin` / `demo`) must never exist on a real
  deployment. Create real accounts with strong, unique passwords.
- **Serve over HTTPS** (reverse proxy with a valid certificate).
  Session cookies are HttpOnly + SameSite=Lax, and Secure in
  production; they still need TLS in front of them.
- **Do not use the Flask development server** in production. Run a
  real WSGI server behind a reverse proxy.
- **Back up the SQLite database** on a schedule and test restores.
  Keep the database file out of git (`.gitignore` covers it) and
  out of any public directory.
- **Keep dependencies current** — Dependabot is configured for
  grouped monthly pip and GitHub Actions updates; review and merge
  them.
- Review role assignments: `admin` can create and delete users.
  Grant it sparingly.

The frozen GitHub Pages demo contains only fictional data and
inert forms; it has no backend and stores nothing.

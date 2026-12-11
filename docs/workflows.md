# Workflows

Every GitHub Actions workflow in this repo, and every action they
use, with vendor, where to find it, and typical usage.

## Workflows

| Workflow | File | Trigger | Purpose |
| --- | --- | --- | --- |
| CI | `.github/workflows/ci.yml` | Push to `main`, pull requests | Install dev deps, run ruff and pytest. |
| Deploy demo to GitHub Pages | `.github/workflows/pages.yml` | Push to `main`, manual dispatch | Validate (ruff + pytest) → build (freeze static demo, upload artifact) → deploy, as separate jobs so a failed deploy can be re-run without re-uploading. |
| Dependabot | `.github/dependabot.yml` | Monthly schedule | Grouped update PRs for GitHub Actions and pip dependencies. |

## Actions used

| Action | Vendor | Link | Typical usage |
| --- | --- | --- | --- |
| `actions/checkout@v7` | GitHub | https://github.com/actions/checkout | Check out the repository onto the runner. First step of almost every job. |
| `actions/setup-python@v7` | GitHub | https://github.com/actions/setup-python | Install a specific Python version (3.12 here) and put it on PATH. |
| `actions/configure-pages@v6` | GitHub | https://github.com/actions/configure-pages | Configure GitHub Pages for the repo before building/deploying a Pages site. |
| `actions/upload-pages-artifact@v5` | GitHub | https://github.com/actions/upload-pages-artifact | Package a static site directory (`_site`) as the `github-pages` artifact. Paired with deploy-pages; bump together. |
| `actions/deploy-pages@v5` | GitHub | https://github.com/actions/deploy-pages | Deploy the uploaded `github-pages` artifact to GitHub Pages. Runs in its own job here. |

## Notes

- The Pages build and deploy steps are deliberately separate jobs:
  uploading and deploying in one job intermittently fails with
  "Found 0 artifact(s)", and re-running a combined job can upload a
  second artifact. With the split, a failed deploy job can simply
  be re-run.
- Dependabot updates are grouped and monthly for both ecosystems,
  so action/dependency bumps arrive as one PR each per month.

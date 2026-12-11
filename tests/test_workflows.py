from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _job_section(workflow: str, job: str) -> str:
    marker = f"\n  {job}:\n"
    start = workflow.index(marker) + len(marker)
    rest = workflow[start:]
    lines = rest.splitlines(keepends=True)
    section = []
    for line in lines:
        if line.startswith("  ") and not line.startswith("    ") \
                and line.strip().endswith(":"):
            break
        section.append(line)
    return "".join(section)


def test_pages_workflow_split_jobs():
    workflow = (
        REPO_ROOT / ".github" / "workflows" / "pages.yml"
    ).read_text(encoding="utf-8")
    validate = _job_section(workflow, "validate")
    build = _job_section(workflow, "build")
    deploy = _job_section(workflow, "deploy")

    assert "ruff check" in validate
    assert "pytest" in validate
    assert "needs: validate" in build
    assert "actions/upload-pages-artifact@v5" in build
    assert "actions/deploy-pages" not in build
    assert "needs: build" in deploy
    assert "actions/deploy-pages@v5" in deploy
    assert "upload-pages-artifact" not in deploy

    assert "actions/checkout@v7" in workflow
    assert "actions/setup-python@v7" in workflow
    assert "actions/configure-pages@v6" in workflow


def test_ci_workflow_runs_ruff_and_pytest():
    workflow = (
        REPO_ROOT / ".github" / "workflows" / "ci.yml"
    ).read_text(encoding="utf-8")
    assert "ruff check" in workflow
    assert "pytest" in workflow


def test_dependabot_grouped_monthly():
    dependabot = (
        REPO_ROOT / ".github" / "dependabot.yml"
    ).read_text(encoding="utf-8")
    assert dependabot.count('interval: "monthly"') == 2
    assert 'package-ecosystem: "github-actions"' in dependabot
    assert 'package-ecosystem: "pip"' in dependabot
    assert dependabot.count("groups:") == 2

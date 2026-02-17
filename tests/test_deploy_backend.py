import os
import pytest

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
ROLES_DIR = os.path.join(DEPLOY_DIR, "roles")
BACKEND_ROLE_DIR = os.path.join(ROLES_DIR, "backend")
TASKS_FILE = os.path.join(BACKEND_ROLE_DIR, "tasks", "main.yml")
TEMPLATES_DIR = os.path.join(BACKEND_ROLE_DIR, "templates")
ENV_TEMPLATE = os.path.join(TEMPLATES_DIR, "env.j2")


def test_backend_role_structure_exists():
    """Verify that the backend role structure exists."""
    assert os.path.isdir(BACKEND_ROLE_DIR), (
        f"backend role directory should exist at {BACKEND_ROLE_DIR}"
    )
    assert os.path.isdir(os.path.join(BACKEND_ROLE_DIR, "tasks")), (
        "Tasks directory should exist"
    )
    assert os.path.isdir(TEMPLATES_DIR), "Templates directory should exist"
    assert os.path.isfile(TASKS_FILE), "main.yml task file should exist"
    assert os.path.isfile(ENV_TEMPLATE), "Backend .env template should exist"


def test_backend_role_content_basic():
    """Verify that the backend role task file has some content."""
    if not os.path.isfile(TASKS_FILE):
        pytest.skip("Task file does not exist yet")

    with open(TASKS_FILE, "r") as f:
        content = f.read()
        assert "- name:" in content, "Tasks file should contain Ansible tasks"
        assert "uv sync" in content, "Should contain uv sync command"


def test_backend_env_template_content():
    """Verify the backend .env template has expected keys."""
    if not os.path.isfile(ENV_TEMPLATE):
        pytest.skip("Template file does not exist yet")

    with open(ENV_TEMPLATE, "r") as f:
        content = f.read()
        assert "DATABASE_URL" in content
        assert "OPENAI_API_KEY" in content

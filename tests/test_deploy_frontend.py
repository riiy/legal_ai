import os
import pytest

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
ROLES_DIR = os.path.join(DEPLOY_DIR, "roles")
FRONTEND_ROLE_DIR = os.path.join(ROLES_DIR, "frontend")
TASKS_FILE = os.path.join(FRONTEND_ROLE_DIR, "tasks", "main.yml")


def test_frontend_role_structure_exists():
    """Verify that the frontend role structure exists."""
    assert os.path.isdir(FRONTEND_ROLE_DIR), (
        f"frontend role directory should exist at {FRONTEND_ROLE_DIR}"
    )
    assert os.path.isdir(os.path.join(FRONTEND_ROLE_DIR, "tasks")), (
        "Tasks directory should exist"
    )
    assert os.path.isfile(TASKS_FILE), "main.yml task file should exist"


def test_frontend_role_content_basic():
    """Verify that the frontend role task file has some content."""
    if not os.path.isfile(TASKS_FILE):
        pytest.skip("Task file does not exist yet")

    with open(TASKS_FILE, "r") as f:
        content = f.read()
        assert "- name:" in content, "Tasks file should contain Ansible tasks"
        # We will check for build steps or sync steps
        assert "npm" in content or "synchronize" in content

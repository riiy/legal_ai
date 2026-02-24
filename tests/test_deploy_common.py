import os
import pytest

# Resolve the project root relative to this test file
# This file is in <root>/tests/
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
ROLES_DIR = os.path.join(DEPLOY_DIR, "roles")
COMMON_ROLE_DIR = os.path.join(ROLES_DIR, "common")
TASKS_FILE = os.path.join(COMMON_ROLE_DIR, "tasks", "main.yml")


def test_common_role_structure_exists():
    """Verify that the common role structure exists."""
    assert os.path.isdir(COMMON_ROLE_DIR), (
        f"Common role directory should exist at {COMMON_ROLE_DIR}"
    )
    assert os.path.isdir(os.path.join(COMMON_ROLE_DIR, "tasks")), (
        "Tasks directory should exist"
    )
    assert os.path.isfile(TASKS_FILE), "main.yml task file should exist"


def test_common_role_content_basic():
    """Verify that the common role task file has some content."""
    if not os.path.isfile(TASKS_FILE):
        pytest.skip("Task file does not exist yet")

    with open(TASKS_FILE, "r") as f:
        content = f.read()
        assert "- name:" in content, "Tasks file should contain Ansible tasks"

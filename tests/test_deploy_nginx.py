import os
import pytest

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
ROLES_DIR = os.path.join(DEPLOY_DIR, "roles")
NGINX_ROLE_DIR = os.path.join(ROLES_DIR, "nginx")
TASKS_FILE = os.path.join(NGINX_ROLE_DIR, "tasks", "main.yml")
TEMPLATES_DIR = os.path.join(NGINX_ROLE_DIR, "templates")
CONF_TEMPLATE = os.path.join(TEMPLATES_DIR, "app.conf.j2")


def test_nginx_role_structure_exists():
    """Verify that the nginx role structure exists."""
    assert os.path.isdir(NGINX_ROLE_DIR), (
        f"nginx role directory should exist at {NGINX_ROLE_DIR}"
    )
    assert os.path.isdir(os.path.join(NGINX_ROLE_DIR, "tasks")), (
        "Tasks directory should exist"
    )
    assert os.path.isdir(TEMPLATES_DIR), "Templates directory should exist"
    assert os.path.isfile(TASKS_FILE), "main.yml task file should exist"
    assert os.path.isfile(CONF_TEMPLATE), "Nginx config template should exist"


def test_nginx_role_content_basic():
    """Verify that the nginx role task file has some content."""
    if not os.path.isfile(TASKS_FILE):
        pytest.skip("Task file does not exist yet")

    with open(TASKS_FILE, "r") as f:
        content = f.read()
        assert "- name:" in content, "Tasks file should contain Ansible tasks"
        assert "nginx" in content, "Should contain nginx installation"


def test_nginx_template_content():
    """Verify the nginx template has basic directives."""
    if not os.path.isfile(CONF_TEMPLATE):
        pytest.skip("Template file does not exist yet")

    with open(CONF_TEMPLATE, "r") as f:
        content = f.read()
        assert "server {" in content
        assert "listen 80" in content
        assert "proxy_pass" in content

import os

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
ROLES_DIR = os.path.join(DEPLOY_DIR, "roles")
BACKEND_ROLE_DIR = os.path.join(ROLES_DIR, "backend")
TASKS_FILE = os.path.join(BACKEND_ROLE_DIR, "tasks", "main.yml")
TEMPLATES_DIR = os.path.join(BACKEND_ROLE_DIR, "templates")
SERVICE_TEMPLATE = os.path.join(TEMPLATES_DIR, "ai_backend.service.j2")


def test_backend_service_template_exists():
    """Verify that the backend systemd service template exists."""
    assert os.path.isfile(SERVICE_TEMPLATE), (
        "Backend systemd service template should exist"
    )


def test_backend_service_template_content():
    """Verify the backend systemd service template has expected content."""
    with open(SERVICE_TEMPLATE, "r") as f:
        content = f.read()
        assert "[Unit]" in content
        assert "[Service]" in content
        assert "ExecStart" in content
        assert "uvicorn" in content


def test_backend_tasks_service_config():
    """Verify that backend tasks include service configuration."""
    with open(TASKS_FILE, "r") as f:
        content = f.read()
        assert "systemd" in content or "template" in content
        assert "ai_backend.service.j2" in content
        assert "systemctl" in content or "state: started" in content

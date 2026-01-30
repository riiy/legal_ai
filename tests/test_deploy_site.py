import os
import pytest

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
SITE_FILE = os.path.join(DEPLOY_DIR, "site.yml")

def test_site_yml_exists():
    """Verify that the site.yml playbook exists."""
    assert os.path.isfile(SITE_FILE), f"site.yml should exist at {SITE_FILE}"

def test_site_yml_content_basic():
    """Verify that site.yml has the correct roles and structure."""
    if not os.path.isfile(SITE_FILE):
        pytest.skip("site.yml does not exist yet")
    
    with open(SITE_FILE, 'r') as f:
        content = f.read()
        assert "hosts: all" in content or "hosts:" in content
        assert "roles:" in content
        assert "- common" in content
        assert "- uv_setup" in content
        assert "- nginx" in content
        assert "- backend" in content
        assert "- frontend" in content
import os
import pytest

# Resolve the project root relative to this test file
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPLOY_DIR = os.path.join(PROJECT_ROOT, "deploy")
SITE_FILE = os.path.join(DEPLOY_DIR, "site.yml")

def test_site_yml_tags_string_check():
    """Verify that site.yml roles have tags assigned using string check."""
    if not os.path.isfile(SITE_FILE):
        pytest.skip("site.yml does not exist yet")
    
    with open(SITE_FILE, 'r') as f:
        content = f.read()
        
        # Check for structure like:
        # - role: backend
        #   tags: backend
        
        assert "role: backend" in content
        assert "tags: backend" in content
        assert "role: frontend" in content
        assert "tags: frontend" in content
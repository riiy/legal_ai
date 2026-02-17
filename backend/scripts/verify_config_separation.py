import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from app.config import settings
from app.services.case_search_service import CaseSearchService


def verify_config():
    print("----- Configuration Verification -----")
    print(f"OPENAI_API_KEY: {'[SET]' if settings.OPENAI_API_KEY else '[NOT SET]'}")
    print(f"OPENAI_BASE_URL: {settings.OPENAI_BASE_URL}")
    print(f"EMBEDDING_API_KEY: {'[SET]' if settings.EMBEDDING_API_KEY else '[NOT SET]'}")
    print(f"EMBEDDING_BASE_URL: {settings.EMBEDDING_BASE_URL}")
    print(f"OPENAI_EMBEDDING_MODEL: {settings.OPENAI_EMBEDDING_MODEL}")
    print(f"EMBEDDING_MODEL: {settings.EMBEDDING_MODEL}")

    service = CaseSearchService()
    print("\n----- CaseSearchService Client -----")
    if service.client:
        print(f"Client Base URL: {service.client.base_url}")
        print(f"Client API Key: {'[MASKED]' if service.client.api_key else '[NONE]'}")
    else:
        print("Client: None")

    # Simulate Embedding Config Overrides
    print("\n----- Simulating Overrides -----")
    settings.EMBEDDING_BASE_URL = "https://embedding.example.com/v1"
    settings.EMBEDDING_API_KEY = "sk-embedding-test-key"

    service_override = CaseSearchService()
    if service_override.client:
        print(f"Override Client Base URL: {service_override.client.base_url}")
        print(f"Override Client API Key: {'[MASKED]' if service_override.client.api_key else '[NONE]'}")

        if str(service_override.client.base_url) == "https://embedding.example.com/v1/":
            print("SUCCESS: Embedding Base URL override works.")
        else:
            print(f"FAILURE: Embedding Base URL override failed. Got {service_override.client.base_url}")
    else:
        print("FAILURE: Override client is None")


if __name__ == "__main__":
    verify_config()

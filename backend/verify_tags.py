import asyncio
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


# Import models to ensure they are registered
from app.services.case_tags_service import CaseTagsService


def flatten_tags(nodes):
    leaves = []
    for node in nodes:
        if not node.get("children"):
            leaves.append(node["name"])
        else:
            leaves.extend(flatten_tags(node["children"]))
    return leaves


async def verify():
    service = CaseTagsService()
    tags = await service.get_tags()
    flat = flatten_tags(tags)
    print(f"Total flattened tags: {len(flat)}")
    print(f"Sample 10 tags: {flat[:10]}")

    # Check if they are all strings
    if all(isinstance(t, str) for t in flat):
        print("Verification SUCCESS: All tags are strings.")
    else:
        print("Verification FAILED: Some tags are not strings.")


if __name__ == "__main__":
    asyncio.run(verify())

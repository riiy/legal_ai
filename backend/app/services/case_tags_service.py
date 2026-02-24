import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import CaseTag

logger = logging.getLogger(__name__)


class CaseTagsService:
    _cache: list[dict[str, Any]] | None = None

    async def get_tags(self, db: AsyncSession | None = None, max_depth: int | None = None) -> list[dict[str, Any]]:
        """
        Returns the hierarchical structure of case tags.
        Uses in-memory caching to avoid repeated DB queries.

        :param db: Optional DB session. If not provided, creates a new one.
        :param max_depth: If provided, limits the depth of the returned hierarchy.
                          Level 1 is the root category (e.g., # Civil).
                          Level 2 is the first sub-category.
        """
        if self._cache is None:
            if db:
                self._cache = await self._fetch_tags(db)
            else:
                async with SessionLocal() as session:
                    self._cache = await self._fetch_tags(session)

        if max_depth is not None:
            return self._filter_by_depth(self._cache, 1, max_depth)

        return self._cache

    async def _fetch_tags(self, db: AsyncSession) -> list[dict[str, Any]]:
        try:
            # Fetch all active tags ordered by level and id
            stmt = select(CaseTag).where(CaseTag.is_active == True).order_by(CaseTag.level, CaseTag.id)
            result = await db.execute(stmt)
            all_tags = result.scalars().all()

            if not all_tags:
                return []

            # Build ID to Node map
            id_map = {}
            root_nodes = []

            # Initialize nodes
            for tag in all_tags:
                node = {
                    "id": tag.id,
                    "name": tag.name,
                    "origin_name": tag.origin_name,
                    "children": [],
                }
                id_map[tag.id] = node

            # Build hierarchy
            for tag in all_tags:
                node = id_map[tag.id]
                if tag.parent_id is None:
                    root_nodes.append(node)
                else:
                    parent_node = id_map.get(tag.parent_id)
                    if parent_node:
                        parent_node["children"].append(node)  # type: ignore[attr-defined]

            return root_nodes

        except Exception as e:
            logger.error(f"Error fetching case tags: {e}")
            return []

    def _filter_by_depth(self, nodes: list[dict[str, Any]], current_depth: int, max_depth: int) -> list[dict[str, Any]]:
        if current_depth > max_depth:
            return []

        filtered_nodes = []
        for node in nodes:
            # Create a shallow copy to avoid modifying the cached nodes
            new_node = node.copy()
            if "children" in node:
                new_node["children"] = self._filter_by_depth(node["children"], current_depth + 1, max_depth)
            filtered_nodes.append(new_node)
        return filtered_nodes

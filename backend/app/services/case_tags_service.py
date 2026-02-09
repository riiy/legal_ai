import os
import re
from pathlib import Path
from typing import List, Dict, Any, Optional


class CaseTagsService:
    _cache: Optional[List[Dict[str, Any]]] = None

    def get_tags(self, max_depth: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Returns the hierarchical structure of case tags.
        Uses in-memory caching to avoid repeated file reads.

        :param max_depth: If provided, limits the depth of the returned hierarchy.
                          Level 1 is the root category (e.g., # Civil).
                          Level 2 is the first sub-category.
        """
        if self._cache is None:
            self._cache = self._parse_file()

        if max_depth is not None:
            return self._filter_by_depth(self._cache, 1, max_depth)

        return self._cache

    def _filter_by_depth(
        self, nodes: List[Dict[str, Any]], current_depth: int, max_depth: int
    ) -> List[Dict[str, Any]]:
        if current_depth > max_depth:
            return []

        filtered_nodes = []
        for node in nodes:
            # Create a shallow copy to avoid modifying the cached nodes
            new_node = node.copy()
            if "children" in node:
                new_node["children"] = self._filter_by_depth(
                    node["children"], current_depth + 1, max_depth
                )
            filtered_nodes.append(new_node)
        return filtered_nodes

    def _get_file_path(self) -> Path:
        # Assuming the file is in the project root, and this file is in backend/app/services/
        # We start from this file's directory
        current_dir = Path(__file__).resolve().parent
        # Go up to project root: services -> app -> backend -> root
        project_root = current_dir.parent.parent.parent
        return project_root / "cases_tags.md"

    def _parse_file(self) -> List[Dict[str, Any]]:
        file_path = self._get_file_path()

        if not file_path.exists():
            # Fallback or error? For now, empty list or maybe check if we are in a different structure
            # If running from backend root, project root is parent
            return []

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            return []

        root_nodes: List[Dict[str, Any]] = []
        stack: List[
            Dict[str, Any]
        ] = []  # Stack of (node, level) - actually just node, we can infer level?
        # Better to keep track of indent levels in the stack or just last nodes at each level.

        # Let's use a list where index is the level.
        # level_nodes[0] is current root, level_nodes[1] is child of root, etc.
        level_nodes: Dict[int, Dict[str, Any]] = {}

        current_root_category = None

        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            # Check for top-level headers (e.g., # 民商事案由)
            if stripped.startswith("# "):
                name = stripped[2:].strip()
                node = {"name": name, "children": []}
                root_nodes.append(node)
                current_root_category = node
                level_nodes = {0: node}  # Reset stack for new root
                continue

            # Check for list items (e.g., - [Code] Name)
            # Determine indentation
            match = re.match(r"^(\s*)-\s+(.+)", line)
            if match:
                indent_str = match.group(1)
                content = match.group(2)

                # Remove bracketed content (e.g., [Code]) and surrounding whitespace
                name = re.sub(r"\[.*?\]\s*", "", content).strip()

                # Calculate level based on 2-space indentation
                indent_len = len(indent_str)
                level = (indent_len // 2) + 1

                node = {"name": name, "children": []}

                if level == 1:
                    # Direct child of the current root category
                    if current_root_category:
                        current_root_category["children"].append(node)
                        level_nodes[1] = node
                else:
                    # Child of the previous level
                    parent = level_nodes.get(level - 1)
                    if parent:
                        parent["children"].append(node)
                        level_nodes[level] = node
                    else:
                        # Fallback if hierarchy is skipped (shouldn't happen with valid file)
                        pass

        return root_nodes

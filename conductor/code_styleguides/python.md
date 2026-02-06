# Python Style Guide

## General
-   **PEP 8:** Follow PEP 8 guidelines for code layout.
-   **Line Length:** Limit lines to 88 characters (Black default).
-   **Indentation:** Use 4 spaces for indentation. No tabs.

## Naming Conventions
-   **Variables/Functions:** `snake_case`
-   **Classes:** `PascalCase`
-   **Constants:** `UPPER_CASE`
-   **Private Members:** `_leading_underscore`

## Typing
-   **Type Hints:** Use type hints for all function arguments and return values.
-   **MyPy:** Code must pass MyPy strict mode analysis.

## Documentation
-   **Docstrings:** Use Google-style docstrings for all public modules, classes, and functions.
-   **Comments:** Use comments to explain *why*, not *what*.

## Imports
-   **Sorting:** Sort imports using `isort` or `ruff`.
-   **Structure:** Standard library -> Third-party -> Local application.

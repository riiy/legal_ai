# TypeScript Style Guide

## General
-   **Strict Mode:** Enable `strict: true` in `tsconfig.json`.
-   **Formatting:** Use Prettier for code formatting.
-   **Linting:** Use ESLint with the recommended TypeScript config.

## Naming Conventions
-   **Variables/Functions:** `camelCase`
-   **Classes/Interfaces/Types:** `PascalCase`
-   **Constants:** `UPPER_CASE` or `camelCase` (for exported constants).
-   **Files:** `camelCase.ts` or `kebab-case.ts` (be consistent).

## Typing
-   **Explicit Types:** Avoid `any`. Use explicit types or `unknown` with type narrowing.
-   **Interfaces vs Types:** Use `interface` for object definitions and `type` for unions/intersections.

## React (if applicable)
-   **Components:** Use functional components with hooks.
-   **Props:** Use interfaces for Prop definitions.
-   **Hooks:** Custom hooks should start with `use`.

## Asynchronous Code
-   **Async/Await:** Prefer `async/await` over `.then()/.catch()`.

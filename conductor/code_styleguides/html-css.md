# HTML & CSS Style Guide

## HTML
-   **Semantic HTML:** Use semantic tags (`<header>`, `<nav>`, `<main>`, `<article>`, `<footer>`) instead of generic `<div>` where appropriate.
-   **Accessibility:** Ensure all `<img>` tags have `alt` attributes. Use ARIA attributes when necessary.
-   **Formatting:** Indent with 2 spaces.

## CSS / SCSS
-   **Naming:** Use BEM (Block Element Modifier) naming convention for plain CSS/SCSS.
-   **Formatting:** Use Prettier for formatting.
-   **Units:** Use `rem` or `em` for font sizes and spacing. Avoid `px` for responsive layouts.

## Tailwind CSS (if applicable)
-   **Utility First:** Prefer utility classes over custom CSS.
-   **Ordering:** Sort utility classes logically (e.g., layout -> spacing -> sizing -> typography -> visual).

# Specification: Modern Homepage (Landing Page)

## Overview
Implement a modern, "Balanced SaaS" styled landing page (Homepage) to introduce the AI Legal Assistant platform to visitors before they log in. The goal is to build trust, explain core features (AI Analysis, Lawyer Matching, Points System), and drive general user registrations while providing a clear entry point for legal professionals.

## Functional Requirements
- **Navigation Bar:**
    - Logo/Brand name.
    - Links to "How it Works" and "Features".
    - "Lawyer Portal" secondary link.
    - "Login" and "Get Started" buttons.
- **Hero Section (Client-Focused):**
    - High-impact headline: e.g., "Smart Legal Help, Powered by AI."
    - Subheadline explaining the value proposition.
    - Primary CTA: "Get Free AI Analysis" (linking to User Registration/Login).
    - Secondary CTA: "Learn More".
- **AI Analysis Preview (Interactive Mockup):**
    - A visually polished, non-functional representation of the AI interface showing a sample case summary, success probability, and legal categories to demonstrate the tool's power.
- **Features & Benefits Section:**
    - Three-column layout highlighting:
        1. **AI Case Analysis:** Speed and depth of preliminary assessment.
        2. **Expert Matching:** How we connect users with the right lawyers.
        3. **Points Economy:** Explaining how users earn and lawyers access leads.
- **How It Works Section:**
    - Step-by-step visual guide (1. Describe Case -> 2. AI Analysis -> 3. Match with Lawyer).
    - Toggle or secondary section for "How it works for Lawyers".
- **Trust & Stats Section:**
    - Visual display of platform impact (e.g., "AI-Powered Insights", "Verified Lawyers", "Cases Analyzed").
- **Footer:**
    - Standard navigation links.
    - "For Lawyers" section.
    - Social icons and copyright information.

## Non-Functional Requirements
- **Style:** "Balanced SaaS" aesthetic—clean light background, ample whitespace, rounded UI elements (Shadcn/UI), and subtle tech-inspired accents.
- **Responsiveness:** Fully optimized for mobile, tablet, and desktop.
- **Performance:** Fast loading times using Vite and optimized assets.

## Acceptance Criteria
- [ ] The landing page is the default route (`/`) for unauthenticated users.
- [ ] All specified sections (Hero, AI Mockup, Features, How it Works, Stats, Footer) are present and responsive.
- [ ] Navigation links correctly anchor to sections or external auth pages.
- [ ] The visual style matches the "Modern/SaaS" requirement and uses the project's tech stack (Tailwind/Shadcn).

## Out of Scope
- Functional AI analysis directly on the landing page (requires login).
- Real-time lawyer search results on the homepage.
- Interactive points dashboard on the homepage.

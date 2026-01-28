# Implementation Plan: Voice Input UI/UX Refactor

## Phase 1: Component Infrastructure & Basic Modal [checkpoint: 701d10b]
- [x] Task: Create `VoiceInputModal` component structure with basic Radix UI Dialog. 691df4c
- [x] Task: Define basic styling and layout for the full-screen overlay. 691df4c
- [x] Task: Implement the central "Stop" button UI. 3ef246b
- [x] Task: Conductor - User Manual Verification 'Phase 1: Infrastructure' (Protocol in workflow.md) 701d10b

## Phase 2: Visual Effects & Animations [checkpoint: 437ac36]
- [x] Task: Implement Glassmorphism background effect for the modal overlay. de8c0a0
- [x] Task: Add "Scale & Fade" entry and exit animations using Framer Motion or CSS Transitions. de8c0a0
- [x] Task: Implement the Ripple/Pulse animation for the voice activity feedback. de8c0a0
- [x] Task: Conductor - User Manual Verification 'Phase 2: Visuals' (Protocol in workflow.md) 437ac36

## Phase 3: Text Display & Logic Integration
- [x] Task: Integrate `useVoiceInput` hook with the new modal component. 4d8c032
- [x] Task: Implement the real-time text display container with auto-scroll logic. 4d8c032
- [x] Task: Add smooth text appearance effect (typewriter/fade) and dynamic hints ("Listening..."). 4d8c032
- [x] Task: Ensure the stop button correctly terminates the session and returns text to the main input. 4d8c032
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Logic' (Protocol in workflow.md)

## Phase 4: Refinement & Testing
- [ ] Task: Write unit tests for `VoiceInputModal` component interaction.
- [ ] Task: Write unit tests for the text auto-scroll and dynamic hint logic.
- [ ] Task: Verify mobile responsiveness and touch interactions for the modal.
- [ ] Task: Final code cleanup and coverage check (>80%).
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Refinement' (Protocol in workflow.md)

# Specification: Voice Input UI/UX Refactor

## Overview
This track aims to refactor the voice input experience. When the voice input button is triggered, a full-screen modal overlay will appear, providing a focused environment for speech-to-text conversion. The goal is to enhance the user experience through improved visual design, interactive feedback, and smooth animations.

## Functional Requirements
- **Full-screen Modal Overlay**: A modal must cover the entire page when voice input is active, preventing interaction with the main input frame and other page elements.
- **Voice Control UI**:
    - A central "Stop" button to terminate the voice input session.
    - Real-time text display located above the stop button.
- **Text Display Features**:
    - **Dynamic Hints**: Display "Listening..." or "Please speak..." when starting or when no sound is detected.
    - **Auto-scroll**: Automatically scroll upward to keep the latest recognized text in view.
    - **Smooth Appearance**: Use a typewriter-like effect or smooth transitions to display recognized text and minimize flickering.
- **Integration**: Must integrate with existing voice recognition logic while replacing the current UI triggers and displays.

## Non-Functional Requirements
- **Visual Design (Glassmorphism)**: The modal background should use a semi-transparent frosted glass effect (high Gaussian blur).
- **Interactive Feedback (Ripple/Pulse)**: The voice/stop button should have a ripple or pulse animation that responds dynamically to the user's voice volume.
- **Animation Experience (Scale & Fade)**: The modal should enter and exit the screen with a subtle scale and fade transition.

## Acceptance Criteria
- [ ] Clicking the voice input button opens the full-screen glassmorphism modal.
- [ ] All other page interactions are blocked while the modal is open.
- [ ] The stop button is prominently displayed in the center.
- [ ] A pulse animation around the button responds to voice activity.
- [ ] Recognized text appears smoothly above the button with auto-scrolling for long passages.
- [ ] Clicking the stop button closes the modal and returns the recognized text to the main input field.
- [ ] Transition animations (Scale & Fade) are smooth and performant.

## Out of Scope
- Changing the underlying speech-to-text engine or API (focus is on UI/UX).
- Adding multi-language selection within this specific UI refactor.

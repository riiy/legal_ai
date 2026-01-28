# Implementation Plan: Fix Voice Input Flow and State Bugs

This plan refactors the voice input flow to remove the preview modal and ensures the recognized transcript is appended directly to the input field in `ProblemDescription.tsx`.

## Phase 1: Preparation and Testing Setup

- [x] Task: Create unit tests for `useVoiceInput` hook
    - [x] Mock `SpeechRecognition` API.
    - [x] Verify `startRecording` and `stopRecording` behavior.
    - [x] Ensure `stopRecording` returns the correct full transcript.
- [x] Task: Create unit tests for `ProblemDescription` component
    - [x] Mock `useVoiceInput` hook.
    - [x] Verify that clicking the voice button (mic) calls `startRecording`.
    - [x] Verify that clicking the stop button (square) appends the transcript to the existing `input` text.
    - [x] Verify that the preview modal is no longer rendered.

## Phase 2: Implementation - Refactor Flow and Fix Bugs

- [x] Task: Refactor `ProblemDescription.tsx` logic 8a50e35
    - [x] Remove `showVoicePreview`, `previewText`, and related state variables.
    - [x] Remove `handleVoiceConfirm`, `handleVoiceCancel`, `handleVoiceRetry`.
    - [x] Remove the `useEffect` that monitors `isRecording` for auto-stop/modal triggering.
    - [x] Update `handleStopAndShowPreview` (rename to `handleStopRecording`) to:
        - Call `stopRecording()`.
        - Append the returned `capturedText` to the current `input` state (adding a space if `input` is not empty).
    - [x] Remove the "Voice Preview Modal" JSX block.
- [x] Task: Update `ProblemDescription.tsx` UI 8a50e35
    - [x] Ensure the recording indicator and "Stop" button use the updated handler.
- [x] Task: Verify `useVoiceInput.ts` consistency 8a50e35
    - [x] Confirm `stopRecording` returns the trimmed combination of `transcript` and `interimTranscript`.

## Phase 3: Verification and Quality Assurance

- [x] Task: Execute all automated tests 8a50e35
    - [ ] Run `npm test` and ensure all tests pass.
- [ ] Task: Conductor - User Manual Verification 'Fix Voice Input Flow' (Protocol in workflow.md)
    - [ ] Manual test: Start recording, speak some words, click stop, and verify text is in input.
    - [ ] Manual test: Type something first, then record, click stop, and verify text is appended.

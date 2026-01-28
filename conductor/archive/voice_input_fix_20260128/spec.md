# Track Specification: Fix Voice Input Flow and State Bugs

## Overview
This track addresses bugs in the voice input feature where the recognized text disappears upon stopping the recording. It also refactors the user flow to be more direct by removing the preview modal and appending the transcript directly to the existing text in the problem description field.

## Functional Requirements
- **Direct Text Appending**: When the user stops recording (clicks the Stop button), the recognized transcript must be **appended** to any existing text in the `ProblemDescription` textarea.
- **State Persistence**: Fix the bug where the `transcript` state is cleared or lost when the `SpeechRecognition` session ends.
- **UI Feedback**: Ensure the microphone button and recording indicators correctly reflect the `isRecording` state from the `useVoiceInput` hook.
- **Simplified Flow**: Remove the "Preview Modal" entirely to streamline the user experience.

## Non-Functional Requirements
- **Browser Compatibility**: Maintain support for Web Speech API in compatible browsers (Chrome, Edge, Safari).
- **Graceful Degradation**: Ensure the UI remains functional and provides clear error messages if the browser does not support speech recognition.

## Acceptance Criteria
- [ ] Clicking the microphone button starts recording.
- [ ] Real-time transcript updates are visible (if applicable in the UI).
- [ ] Clicking the stop button ends recording and the full transcript is appended to the text already in the main input box.
- [ ] No modal appears after stopping the recording.
- [ ] The input box retains all previously typed text.

## Out of Scope
- Backend changes for speech-to-text.
- Support for non-compatible browsers.

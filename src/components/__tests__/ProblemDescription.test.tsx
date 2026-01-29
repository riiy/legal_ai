import { render, screen, fireEvent } from '@testing-library/react';
import { ProblemDescription } from '../ProblemDescription';
import { describe, it, expect, vi, beforeEach } from 'vitest';

// State variables for dynamic mocking
let isRecording = false;
const startRecordingMock = vi.fn(() => { isRecording = true; });
const stopRecordingMock = vi.fn(() => { isRecording = false; return 'Recognized text'; });
const resetTranscriptMock = vi.fn();

// Mock useVoiceInput
vi.mock('../../hooks/useVoiceInput', () => ({
    useVoiceInput: () => ({
        isRecording,
        isSupported: true,
        transcript: '',
        interimTranscript: '',
        error: null,
        startRecording: startRecordingMock,
        stopRecording: stopRecordingMock,
        resetTranscript: resetTranscriptMock,
    })
}));

// Mock useAuth
vi.mock('../../contexts/AuthContext', () => ({
    useAuth: () => ({
        session: { access_token: 'fake-token' },
        logout: vi.fn(),
        login: vi.fn(),
        user: { name: 'Test User' },
        loading: false
    })
}));

// Mock VoiceInputModal
vi.mock('../VoiceInputModal', () => ({
    VoiceInputModal: ({ isOpen, onStopRecording }: any) => {
        if (!isOpen) return null;
        return (
            <div data-testid="voice-modal">
                <button onClick={onStopRecording} aria-label="停止">停止</button>
            </div>
        );
    }
}));

describe('ProblemDescription', () => {
    const mockOnUpdateConversation = vi.fn();
    const mockOnNext = vi.fn();

    beforeEach(() => {
        vi.clearAllMocks();
        isRecording = false;
        window.HTMLElement.prototype.scrollIntoView = vi.fn();
    });

    const renderComponent = () => {
        return render(
            <ProblemDescription
                caseId="test-case"
                conversation={[]}
                onUpdateConversation={mockOnUpdateConversation}
                onNext={mockOnNext}
            />
        );
    };

    it('should start recording when mic button is clicked', () => {
        renderComponent();
        const micButton = screen.getByTitle('语音输入');
        fireEvent.click(micButton);
        expect(startRecordingMock).toHaveBeenCalled();
    });

    it('should stop recording and append text to input when stop button is clicked', () => {
        const { rerender } = renderComponent();

        // 1. Start recording
        const micButton = screen.getByTitle('语音输入');
        fireEvent.click(micButton);
        
        // Rerender to pick up new isRecording state
        rerender(
            <ProblemDescription
                caseId="test-case"
                conversation={[]}
                onUpdateConversation={mockOnUpdateConversation}
                onNext={mockOnNext}
            />
        );

        // 2. Click stop in the modal
        const stopButton = screen.getByLabelText('停止');
        fireEvent.click(stopButton);

        expect(stopRecordingMock).toHaveBeenCalled();
        
        const textarea = screen.getByPlaceholderText('输入您的问题或回答...');
        expect((textarea as HTMLTextAreaElement).value).toContain('Recognized text');
    });

    it('should not show preview modal when recording stops', () => {
        const { rerender } = renderComponent();

        // 1. Start
        fireEvent.click(screen.getByTitle('语音输入'));
        rerender(
            <ProblemDescription
                caseId="test-case"
                conversation={[]}
                onUpdateConversation={mockOnUpdateConversation}
                onNext={mockOnNext}
            />
        );

        // 2. Stop
        fireEvent.click(screen.getByLabelText('停止'));

        expect(screen.queryByText('语音输入结果')).toBeNull();
    });
});

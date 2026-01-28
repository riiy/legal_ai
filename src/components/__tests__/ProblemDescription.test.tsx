import { render, screen, fireEvent } from '@testing-library/react';
import { ProblemDescription } from '../ProblemDescription';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { AuthContext } from '../../contexts/AuthContext';

// Mock useVoiceInput
vi.mock('../../hooks/useVoiceInput', () => ({
    useVoiceInput: vi.fn()
}));

// Mock useAuth
vi.mock('../../contexts/AuthContext', () => ({
    useAuth: vi.fn()
}));

import { useVoiceInput } from '../../hooks/useVoiceInput';
import { useAuth } from '../../contexts/AuthContext';

const mockUseVoiceInput = useVoiceInput as any;
const mockUseAuth = useAuth as any;

describe('ProblemDescription', () => {
    const mockOnUpdateConversation = vi.fn();
    const mockOnNext = vi.fn();
    const mockAuthValue = {
        session: { access_token: 'fake-token' },
        logout: vi.fn(),
        login: vi.fn(),
        user: null,
        loading: false
    };

    beforeEach(() => {
        vi.clearAllMocks();
        // Mock scrollIntoView
        window.HTMLElement.prototype.scrollIntoView = vi.fn();
        mockUseAuth.mockReturnValue(mockAuthValue);
        mockUseVoiceInput.mockReturnValue({
            isRecording: false,
            isSupported: true,
            transcript: '',
            interimTranscript: '',
            error: null,
            startRecording: vi.fn(),
            stopRecording: vi.fn(),
            resetTranscript: vi.fn(),
        });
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
        const startRecording = vi.fn();
        mockUseVoiceInput.mockReturnValue({
            ...mockUseVoiceInput(),
            startRecording
        });

        renderComponent();

        const micButton = screen.getByTitle('语音输入');
        fireEvent.click(micButton);

        expect(startRecording).toHaveBeenCalled();
    });

    it('should stop recording and append text to input when stop button is clicked', () => {
        const stopRecording = vi.fn().mockReturnValue('Recognized text');
        mockUseVoiceInput.mockReturnValue({
            ...mockUseVoiceInput(),
            isRecording: true,
            stopRecording
        });

        renderComponent();

        // When recording, the button title might change or there's a specific "停止" button
        const stopButton = screen.getByText('停止');
        fireEvent.click(stopButton);

        expect(stopRecording).toHaveBeenCalled();
        
        // Check if textarea contains the text
        const textarea = screen.getByPlaceholderText('输入您的问题或回答...');
        // Note: Currently it might NOT append because we haven't implemented it yet.
        // This is the RED phase.
        expect((textarea as HTMLTextAreaElement).value).toContain('Recognized text');
    });

    it('should not show preview modal when recording stops', () => {
        mockUseVoiceInput.mockReturnValue({
            ...mockUseVoiceInput(),
            isRecording: true,
            stopRecording: vi.fn().mockReturnValue('Recognized text')
        });

        renderComponent();

        const stopButton = screen.getByText('停止');
        fireEvent.click(stopButton);

        // Preview modal header text
        expect(screen.queryByText('语音输入结果')).toBeNull();
    });
});

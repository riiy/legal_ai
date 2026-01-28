import { renderHook, act } from '@testing-library/react';
import { useVoiceInput } from '../useVoiceInput';
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

describe('useVoiceInput', () => {
    let mockSpeechRecognition: any;

    beforeEach(() => {
        // Mock SpeechRecognition
        mockSpeechRecognition = {
            start: vi.fn(),
            stop: vi.fn(),
            abort: vi.fn(),
            continuous: false,
            interimResults: false,
            lang: '',
            onresult: null,
            onerror: null,
            onend: null,
            onstart: null,
        };

        const MockSpeechRecognitionConstructor = vi.fn(() => mockSpeechRecognition);
        
        // Assign to window
        // @ts-ignore
        window.SpeechRecognition = function() { return mockSpeechRecognition; };
        // @ts-ignore
        window.webkitSpeechRecognition = function() { return mockSpeechRecognition; };
    });

    afterEach(() => {
        vi.clearAllMocks();
        delete (window as any).SpeechRecognition;
        delete (window as any).webkitSpeechRecognition;
    });

    it('should initialize with correct default state', () => {
        const { result } = renderHook(() => useVoiceInput());

        expect(result.current.isRecording).toBe(false);
        expect(result.current.isSupported).toBe(true);
        expect(result.current.transcript).toBe('');
        expect(result.current.interimTranscript).toBe('');
        expect(result.current.error).toBeNull();
    });

    it('should start recording when startRecording is called', () => {
        const { result } = renderHook(() => useVoiceInput());

        act(() => {
            result.current.startRecording();
        });

        expect(mockSpeechRecognition.start).toHaveBeenCalled();
        
        // Simulate onstart event
        act(() => {
            if (mockSpeechRecognition.onstart) {
                mockSpeechRecognition.onstart();
            }
        });

        expect(result.current.isRecording).toBe(true);
        expect(result.current.error).toBeNull();
    });

    it('should handle speech results correctly', () => {
        const { result } = renderHook(() => useVoiceInput());

        act(() => {
            result.current.startRecording();
        });

        // Simulate onstart
        act(() => {
            if (mockSpeechRecognition.onstart) {
                mockSpeechRecognition.onstart();
            }
        });

        // Simulate result event
        const mockEvent = {
            resultIndex: 0,
            results: {
                length: 1,
                item: (index: number) => mockEvent.results[index],
                0: {
                    isFinal: true,
                    0: { transcript: 'Hello World' }
                }
            }
        };

        act(() => {
            if (mockSpeechRecognition.onresult) {
                mockSpeechRecognition.onresult(mockEvent as any);
            }
        });

        expect(result.current.transcript).toBe('Hello World');
    });

    it('should stop recording and return transcript when stopRecording is called', () => {
        const { result } = renderHook(() => useVoiceInput());

        act(() => {
            result.current.startRecording();
        });

        // Simulate recording some text
        const mockEvent = {
            resultIndex: 0,
            results: {
                length: 1,
                item: (index: number) => mockEvent.results[index],
                0: {
                    isFinal: true,
                    0: { transcript: 'Hello World' }
                }
            }
        };

        act(() => {
            if (mockSpeechRecognition.onstart) mockSpeechRecognition.onstart();
            if (mockSpeechRecognition.onresult) mockSpeechRecognition.onresult(mockEvent as any);
        });

        let capturedText = '';
        act(() => {
            capturedText = result.current.stopRecording();
        });

        expect(mockSpeechRecognition.stop).toHaveBeenCalled();
        expect(result.current.isRecording).toBe(false);
        expect(capturedText).toBe('Hello World');
    });
});

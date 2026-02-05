import { useState, useCallback, useRef, useEffect } from 'react';

// Web Speech API types
interface SpeechRecognitionEvent extends Event {
    resultIndex: number;
    results: SpeechRecognitionResultList;
}

interface SpeechRecognitionResultList {
    length: number;
    item(index: number): SpeechRecognitionResult;
    [index: number]: SpeechRecognitionResult;
}

interface SpeechRecognitionResult {
    length: number;
    item(index: number): SpeechRecognitionAlternative;
    [index: number]: SpeechRecognitionAlternative;
    isFinal: boolean;
}

interface SpeechRecognitionAlternative {
    transcript: string;
    confidence: number;
}

interface SpeechRecognitionErrorEvent extends Event {
    error: string;
    message: string;
}

interface SpeechRecognition extends EventTarget {
    continuous: boolean;
    interimResults: boolean;
    lang: string;
    onresult: ((event: SpeechRecognitionEvent) => void) | null;
    onerror: ((event: SpeechRecognitionErrorEvent) => void) | null;
    onend: (() => void) | null;
    onstart: (() => void) | null;
    start(): void;
    stop(): void;
    abort(): void;
}

declare global {
    interface Window {
        SpeechRecognition: new () => SpeechRecognition;
        webkitSpeechRecognition: new () => SpeechRecognition;
    }
}

export interface UseVoiceInputReturn {
    // State
    isRecording: boolean;
    isSupported: boolean;
    transcript: string;
    interimTranscript: string;
    error: string | null;

    // Actions
    startRecording: () => void;
    stopRecording: () => string; // Returns the captured text
    resetTranscript: () => void;
    getCurrentText: () => string;
}

export function useVoiceInput(): UseVoiceInputReturn {
    const [isRecording, setIsRecording] = useState(false);
    const [transcript, setTranscript] = useState('');
    const [interimTranscript, setInterimTranscript] = useState('');
    const [error, setError] = useState<string | null>(null);

    const recognitionRef = useRef<SpeechRecognition | null>(null);

    // Use refs to track the latest values (for synchronous access)
    const transcriptRef = useRef('');
    const interimTranscriptRef = useRef('');

    // Check if browser supports Web Speech API
    const isSupported = typeof window !== 'undefined' &&
        !!(window.SpeechRecognition || window.webkitSpeechRecognition);

    // Initialize recognition instance
    const getRecognition = useCallback((): SpeechRecognition | null => {
        if (!isSupported) return null;

        const SpeechRecognitionClass = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognitionClass();

        // Configure recognition
        recognition.continuous = true;      // Keep recording until manually stopped
        recognition.interimResults = true;  // Get interim results for real-time display
        recognition.lang = 'zh-CN';         // Chinese language

        return recognition;
    }, [isSupported]);

    // Start recording
    const startRecording = useCallback(() => {
        if (!isSupported) {
            setError('您的浏览器不支持语音输入功能，请使用 Chrome 或 Edge 浏览器');
            return;
        }

        setError(null);
        setTranscript('');
        setInterimTranscript('');
        transcriptRef.current = '';
        interimTranscriptRef.current = '';

        const recognition = getRecognition();
        if (!recognition) return;

        recognition.onstart = () => {
            setIsRecording(true);
        };

        recognition.onresult = (event: SpeechRecognitionEvent) => {
            let finalTranscript = '';
            let currentInterim = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const result = event.results[i];
                if (result.isFinal) {
                    finalTranscript += result[0].transcript;
                } else {
                    currentInterim += result[0].transcript;
                }
            }

            if (finalTranscript) {
                transcriptRef.current += finalTranscript;
                setTranscript(transcriptRef.current);
            }
            interimTranscriptRef.current = currentInterim;
            setInterimTranscript(currentInterim);
        };

        recognition.onerror = (event: SpeechRecognitionErrorEvent) => {
            console.error('Speech recognition error:', event.error);

            switch (event.error) {
                case 'no-speech':
                    setError('未检测到语音，请重试');
                    break;
                case 'audio-capture':
                    setError('无法访问麦克风，请检查权限设置');
                    break;
                case 'not-allowed':
                    setError('麦克风权限被拒绝，请在浏览器设置中允许访问');
                    break;
                case 'network':
                    setError('网络错误，请检查网络连接');
                    break;
                default:
                    setError(`语音识别错误: ${event.error}`);
            }

            setIsRecording(false);
        };

        recognition.onend = () => {
            setIsRecording(false);
        };

        recognitionRef.current = recognition;

        try {
            recognition.start();
        } catch (e) {
            console.error('Failed to start recognition:', e);
            setError('无法启动语音识别');
        }
    }, [isSupported, getRecognition]);

    // Stop recording and return the captured text
    const stopRecording = useCallback((): string => {
        // Capture the text BEFORE stopping using refs (synchronous access)
        const capturedText = (transcriptRef.current + interimTranscriptRef.current).trim();

        if (recognitionRef.current) {
            recognitionRef.current.stop();
            recognitionRef.current = null;
        }
        setIsRecording(false);

        return capturedText;
    }, []);

    // Reset transcript
    const resetTranscript = useCallback(() => {
        setTranscript('');
        setInterimTranscript('');
        transcriptRef.current = '';
        interimTranscriptRef.current = '';
        setError(null);
    }, []);

    // Get current text synchronousy from refs
    const getCurrentText = useCallback(() => {
        return (transcriptRef.current + interimTranscriptRef.current).trim();
    }, []);

    // Cleanup on unmount
    useEffect(() => {
        return () => {
            if (recognitionRef.current) {
                recognitionRef.current.abort();
                recognitionRef.current = null;
            }
        };
    }, []);

    return {
        isRecording,
        isSupported,
        transcript,
        interimTranscript,
        error,
        startRecording,
        stopRecording,
        resetTranscript,
        getCurrentText,
    };
}

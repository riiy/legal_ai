import { useState, useRef, useEffect } from 'react';
import { Send, MessageCircle, Sparkles, Mic, MicOff, Square, X, RotateCcw, Check } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useVoiceInput } from '../hooks/useVoiceInput';


const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface ProblemDescriptionProps {
  caseId: string | undefined;
  conversation: Message[];
  onUpdateConversation: (conversation: Message[]) => void;
  onCaseCreated?: (id: string) => void;
  onNext: () => void;
}

export function ProblemDescription({
  caseId,
  conversation,
  onUpdateConversation,
  onCaseCreated,
  onNext,
}: ProblemDescriptionProps) {
  const { session, logout } = useAuth();
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Voice input state
  const {
    isRecording,
    isSupported: isVoiceSupported,
    transcript,
    interimTranscript,
    error: voiceError,
    startRecording,
    stopRecording,
    resetTranscript,
  } = useVoiceInput();

  const [showVoicePreview, setShowVoicePreview] = useState(false);
  const [previewText, setPreviewText] = useState('');
  const wasRecordingRef = useRef(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [conversation]);

  // Initialize with welcome message
  useEffect(() => {
    if (conversation.length === 0) {
      const welcomeMessage: Message = {
        role: 'assistant',
        content:
          '您好！我是AI法律助手。请告诉我您遇到的法律问题，我会帮您理清头绪。比如"我在健身房摔伤了"、"房东不退押金"等等。',
      };
      onUpdateConversation([welcomeMessage]);
    }
  }, []);


  useEffect(() => {
    // Handle auto-stop case (e.g. browser stops recording automatically or silence)
    // Only trigger if we weren't already showing the preview (which handles manual stop)
    if (wasRecordingRef.current && !isRecording && !showVoicePreview) {
      if (transcript || interimTranscript) {
        const fullText = (transcript + interimTranscript).trim();
        if (fullText) {
          setPreviewText(fullText);
          setShowVoicePreview(true);
        }
      }
    }
    wasRecordingRef.current = isRecording;
  }, [isRecording, transcript, interimTranscript, showVoicePreview]);

  const handleSend = async () => {
    if (!input.trim()) return;

    // If no caseId exists, we need to create the case first
    let activeCaseId = caseId;
    if (!activeCaseId) {
      // Create a new case on the first message
      const newId = crypto.randomUUID();
      try {
        const createResponse = await fetch(`${API_BASE}/api/cases`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${session?.access_token}`,
          },
          body: JSON.stringify({
            id: newId,
            conversation: [],
            evidence: [],
            status: 'draft',
          }),
        });
        if (createResponse.status === 401) {
          logout();
          return;
        }
        if (!createResponse.ok) {
          throw new Error('Failed to create case');
        }
        const data = await createResponse.json();
        activeCaseId = data.id;
        // Notify parent about the new case ID
        if (onCaseCreated) {
          onCaseCreated(activeCaseId as string);
        }
      } catch (error) {
        console.error('Failed to create case:', error);
        return;
      }
    }

    const userMessage: Message = { role: 'user', content: input };
    const newConversation = [...conversation, userMessage];
    onUpdateConversation(newConversation);
    setInput('');
    setIsTyping(true);

    try {
      const response = await fetch(`${API_BASE}/api/cases/${activeCaseId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${session?.access_token}`,
        },
        body: JSON.stringify({ message: input }),
      });

      if (response.status === 401) {
        // Token expired or invalid, redirect to login
        logout();
        return;
      }

      if (!response.ok) {
        throw new Error('Chat request failed');
      }

      const data = await response.json();
      const assistantMessage: Message = {
        role: 'assistant',
        content: data.response,
      };
      onUpdateConversation([...newConversation, assistantMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: '抱歉，我遇到了一些问题。请稍后再试。',
      };
      onUpdateConversation([...newConversation, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Voice input handlers
  const handleStopAndShowPreview = () => {
    // stopRecording now returns the captured text (using refs for synchronous access)
    const capturedText = stopRecording();

    if (capturedText) {
      setPreviewText(capturedText);
      setShowVoicePreview(true);
    }
  };

  const handleVoiceButtonClick = () => {
    if (isRecording) {
      handleStopAndShowPreview();
    } else {
      resetTranscript();
      startRecording();
    }
  };

  const handleVoiceConfirm = () => {
    setInput(prev => prev ? prev + ' ' + previewText : previewText);
    setShowVoicePreview(false);
    setPreviewText('');
    resetTranscript();
  };

  const handleVoiceCancel = () => {
    setShowVoicePreview(false);
    setPreviewText('');
    resetTranscript();
  };

  const handleVoiceRetry = () => {
    setShowVoicePreview(false);
    setPreviewText('');
    resetTranscript();
    startRecording();
  };

  // Get display text for current recording
  const currentRecordingText = transcript + interimTranscript;

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-4">
        <div className="flex items-center gap-3">
          <MessageCircle className="w-6 h-6" />
          <div>
            <h2 className="font-semibold">第一步：描述您的法律问题</h2>
            <p className="text-sm text-blue-100 mt-1">
              像聊天一样告诉我您的困扰，我会通过提问帮您理清问题
            </p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="h-[500px] overflow-y-auto p-6 space-y-4 bg-gray-50">
        {conversation.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-3 ${message.role === 'user'
                ? 'bg-blue-600 text-white'
                : 'bg-white border border-gray-200 text-gray-800'
                }`}
            >
              {message.role === 'assistant' && (
                <div className="flex items-center gap-2 mb-2">
                  <Sparkles className="w-4 h-4 text-blue-600" />
                  <span className="text-xs font-medium text-blue-600">
                    AI助手
                  </span>
                </div>
              )}
              <p className="whitespace-pre-wrap">{message.content}</p>
            </div>
          </div>
        ))}

        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-2xl px-4 py-3">
              <div className="flex items-center gap-2">
                <div className="flex gap-1">
                  <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                  <span
                    className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: '0.1s' }}
                  />
                  <span
                    className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: '0.2s' }}
                  />
                </div>
                <span className="text-sm text-gray-500">AI正在思考...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Recording indicator */}
      {isRecording && (
        <div className="border-t border-gray-200 px-4 py-3 bg-red-50">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <span className="relative flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
              </span>
              <span className="text-sm font-medium text-red-600">正在录音...</span>
            </div>
            <button
              onClick={handleStopAndShowPreview}
              className="ml-auto px-3 py-1.5 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors flex items-center gap-2 text-sm"
            >
              <Square className="w-4 h-4" />
              停止
            </button>
          </div>
          {currentRecordingText && (
            <div className="mt-2 p-2 bg-white rounded-lg border border-red-200">
              <p className="text-sm text-gray-600">
                {transcript}
                <span className="text-gray-400">{interimTranscript}</span>
              </p>
            </div>
          )}
        </div>
      )}

      {/* Voice error message */}
      {voiceError && !isRecording && (
        <div className="border-t border-gray-200 px-4 py-2 bg-yellow-50">
          <p className="text-sm text-yellow-700">{voiceError}</p>
        </div>
      )}

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex gap-3">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder="输入您的问题或回答..."
            className="flex-1 resize-none border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={3}
          />
          <div className="flex flex-col gap-2">
            {/* Voice input button */}
            {isVoiceSupported && (
              <button
                onClick={handleVoiceButtonClick}
                disabled={isTyping}
                className={`px-4 py-3 rounded-lg transition-colors flex items-center justify-center ${isRecording
                  ? 'bg-red-600 text-white hover:bg-red-700'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200 border border-gray-300'
                  } disabled:bg-gray-200 disabled:cursor-not-allowed`}
                title={isRecording ? '停止录音' : '语音输入'}
              >
                {isRecording ? (
                  <MicOff className="w-5 h-5" />
                ) : (
                  <Mic className="w-5 h-5" />
                )}
              </button>
            )}
            {/* Send button */}
            <button
              onClick={handleSend}
              disabled={!input.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
            >
              <Send className="w-5 h-5" />
              发送
            </button>
          </div>
        </div>

        {conversation.length >= 5 && (
          <div className="mt-4 pt-4 border-t border-gray-200">
            <button
              onClick={onNext}
              className="w-full px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium"
            >
              信息已充分，进入下一步 →
            </button>
          </div>
        )}
      </div>

      {/* Voice Preview Modal */}
      {showVoicePreview && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl max-w-lg w-full">
            {/* Modal Header */}
            <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
              <h3 className="font-semibold text-lg">语音输入结果</h3>
              <button
                onClick={handleVoiceCancel}
                className="text-gray-400 hover:text-gray-600 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-6">
              <p className="text-sm text-gray-500 mb-2">您可以编辑以下内容：</p>
              <textarea
                value={previewText}
                onChange={(e) => setPreviewText(e.target.value)}
                className="w-full resize-none border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                rows={5}
                placeholder="语音转换的内容将显示在这里..."
              />
            </div>

            {/* Modal Footer */}
            <div className="flex items-center justify-between px-6 py-4 border-t border-gray-200 bg-gray-50 rounded-b-xl">
              <div className="flex gap-2">
                <button
                  onClick={handleVoiceRetry}
                  className="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2"
                >
                  <RotateCcw className="w-4 h-4" />
                  重新录制
                </button>
                <button
                  onClick={handleVoiceCancel}
                  className="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  取消
                </button>
              </div>
              <button
                onClick={handleVoiceConfirm}
                disabled={!previewText.trim()}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
              >
                <Check className="w-4 h-4" />
                确认使用
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}


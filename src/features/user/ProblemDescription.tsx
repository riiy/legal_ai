import { useState, useRef, useEffect } from 'react';
import { API_BASE } from '../../utils/api';
import { Send, MessageCircle, Sparkles, Mic, MicOff } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { useVoiceInput } from '../../hooks/useVoiceInput';
import { VoiceInputModal } from './VoiceInputModal';
import { MarkdownRenderer } from '../../components/shared/MarkdownRenderer';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  suggestedReplies?: string[];
  replyType?: 'single' | 'multiple'; // Added for multi-select functionality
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
  const [selectedReplies, setSelectedReplies] = useState<
    Record<string, Set<string>>
  >({});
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

  const wasRecordingRef = useRef(false);
  const [isVoiceModalOpen, setIsVoiceModalOpen] = useState(false);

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
  }, [conversation.length, onUpdateConversation]);

  useEffect(() => {
    // Handle auto-stop case (e.g. browser stops recording automatically or silence)
    if (wasRecordingRef.current && !isRecording) {
      const fullText = (transcript + interimTranscript).trim();
      if (fullText) {
        setInput(prev => (prev ? prev + ' ' + fullText : fullText));
        resetTranscript();
      }
      setIsVoiceModalOpen(false);
    }
    wasRecordingRef.current = isRecording;
  }, [isRecording, transcript, interimTranscript]);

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
            Authorization: `Bearer ${session?.access_token}`,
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
      const response = await fetch(
        `${API_BASE}/api/cases/${activeCaseId}/chat`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${session?.access_token}`,
          },
          body: JSON.stringify({ message: input }),
        },
      );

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
        suggestedReplies: data.suggested_replies,
        replyType: data.reply_type || 'single', // Default to 'single' if not provided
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

  const handleToggleReply = (
    messageId: string,
    reply: string,
    isDisabled: boolean,
  ) => {
    if (isDisabled) return;

    setSelectedReplies(prev => {
      const currentSelections = new Set(prev[messageId]);

      if (currentSelections.has(reply)) {
        currentSelections.delete(reply);
      } else {
        currentSelections.add(reply);
      }

      return {
        ...prev,
        [messageId]: currentSelections,
      };
    });
  };

  const handleSendSelectedReplies = async (messageIndex: number) => {
    const message = conversation[messageIndex];
    if (!message || !message.suggestedReplies) return;

    const messageId = `${messageIndex}-0`; // Using first index for the group
    const selected = Array.from(selectedReplies[messageId] || []);

    if (selected.length === 0) return;

    // Join selected replies with commas or another separator
    const combinedReply = selected.join(', ');

    // 1. Ensure case exists
    let activeCaseId = caseId;
    if (!activeCaseId) {
      return;
    }

    const userMessage: Message = { role: 'user', content: combinedReply };
    const newConversation = [...conversation, userMessage];
    onUpdateConversation(newConversation);
    setInput('');
    setIsTyping(true);

    // Clear selections after sending
    setSelectedReplies(prev => {
      const newState = { ...prev };
      delete newState[messageId];
      return newState;
    });

    try {
      const response = await fetch(
        `${API_BASE}/api/cases/${activeCaseId}/chat`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${session?.access_token}`,
          },
          body: JSON.stringify({ message: combinedReply }),
        },
      );

      if (response.status === 401) {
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
        suggestedReplies: data.suggested_replies,
        replyType: data.reply_type || 'single', // Default to 'single' if not provided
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

  const handleQuickReply = async (reply: string) => {
    // 1. Ensure case exists (logic duplicated from handleSend, but slightly simplified)
    let activeCaseId = caseId;
    if (!activeCaseId) {
      // If quick reply is used on the very first message (unlikely but possible if we add default suggestions later)
      // We'll just rely on the existing caseId or fail gracefully for now,
      // as quick replies usually come from the *assistant* which implies a case exists.
      return;
    }

    const userMessage: Message = { role: 'user', content: reply };
    const newConversation = [...conversation, userMessage];
    onUpdateConversation(newConversation);
    setInput('');
    setIsTyping(true);

    // Clear any selections when sending a single reply
    setSelectedReplies({});

    try {
      const response = await fetch(
        `${API_BASE}/api/cases/${activeCaseId}/chat`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${session?.access_token}`,
          },
          body: JSON.stringify({ message: reply }),
        },
      );

      if (response.status === 401) {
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
        suggestedReplies: data.suggested_replies,
        replyType: data.reply_type || 'single', // Default to 'single' if not provided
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

  // Voice input handlers
  const handleStopRecording = () => {
    const capturedText = stopRecording();
    if (capturedText) {
      setInput(prev => (prev ? prev + ' ' + capturedText : capturedText));
      resetTranscript();
    }
    setIsVoiceModalOpen(false);
  };

  const handleVoiceButtonClick = () => {
    if (isRecording) {
      handleStopRecording();
    } else {
      resetTranscript();
      startRecording();
      setIsVoiceModalOpen(true);
    }
  };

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
      {/* Messages */}
      <div className="h-[calc(100vh-280px)] min-h-[400px] overflow-y-auto p-4 md:p-6 space-y-4 bg-gray-50">
        {conversation.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[90%] md:max-w-[80%] rounded-2xl px-4 py-3 ${
                message.role === 'user'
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
              <MarkdownRenderer
                content={message.content}
                className={
                  message.role === 'user'
                    ? 'prose-invert text-white'
                    : 'text-gray-800'
                }
              />

              {message.role === 'assistant' &&
                message.suggestedReplies &&
                message.suggestedReplies.length > 0 && (
                  <div className="mt-4 pt-3 border-t border-gray-100">
                    <p className="text-xs text-gray-400 mb-2">
                      您可以点击快速回复：
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {message.suggestedReplies.map((reply, idx) => {
                        const messageId = `${index}-${idx}`;
                        const isSelected =
                          selectedReplies[messageId]?.has(reply) || false;

                        if (message.replyType === 'multiple') {
                          // Multiple selection mode - use checkboxes/toggle buttons
                          return (
                            <button
                              key={idx}
                              onClick={() =>
                                handleToggleReply(messageId, reply, isTyping)
                              }
                              disabled={isTyping}
                              className={`px-3 py-1.5 text-xs md:text-sm rounded-full transition-colors border ${
                                isSelected
                                  ? 'bg-blue-500 text-white border-blue-600'
                                  : 'bg-blue-50 text-blue-400 border-blue-100 hover:bg-blue-100 hover:text-blue-600'
                              } disabled:opacity-50 disabled:cursor-not-allowed`}
                            >
                              {reply}
                            </button>
                          );
                        } else {
                          // Single selection mode - traditional buttons
                          return (
                            <button
                              key={idx}
                              onClick={() => handleQuickReply(reply)}
                              disabled={isTyping}
                              className="px-3 py-1.5 text-xs md:text-sm bg-blue-50 text-blue-400 rounded-full hover:bg-blue-100 hover:text-blue-600 transition-colors border border-blue-100 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                              {reply}
                            </button>
                          );
                        }
                      })}
                    </div>
                    {message.replyType === 'multiple' && (
                      <div className="mt-2">
                        <button
                          onClick={() => handleSendSelectedReplies(index)}
                          disabled={
                            isTyping ||
                            !selectedReplies[`${index}-0`] ||
                            selectedReplies[`${index}-0`].size === 0
                          }
                          className="px-3 py-1.5 text-xs bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          发送选择
                        </button>
                      </div>
                    )}
                  </div>
                )}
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

      {/* Voice Input Modal */}
      <VoiceInputModal
        isOpen={isVoiceModalOpen}
        onClose={handleStopRecording}
        transcript={transcript}
        interimTranscript={interimTranscript}
        isRecording={isRecording}
        onStopRecording={handleStopRecording}
      />

      {/* Voice error message */}
      {voiceError && !isRecording && (
        <div className="border-t border-gray-200 px-4 py-2 bg-yellow-50">
          <p className="text-sm text-yellow-700">{voiceError}</p>
        </div>
      )}

      {/* Input Area */}
      <div className="border-t border-gray-200 p-3 md:p-4 bg-white">
        <div className="flex gap-2 md:gap-3">
          <textarea
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder="输入您的问题..."
            className="flex-1 resize-none border border-gray-300 rounded-lg px-3 py-2 md:px-4 md:py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm md:text-base"
            rows={1}
            style={{ minHeight: '44px', maxHeight: '120px' }}
          />
          <div className="flex gap-2 items-end">
            {/* Voice input button */}
            {isVoiceSupported && (
              <button
                onClick={handleVoiceButtonClick}
                disabled={isTyping}
                className={`w-11 h-11 rounded-lg transition-colors flex items-center justify-center flex-shrink-0 ${
                  isRecording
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
              className="px-4 md:px-6 h-11 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2 flex-shrink-0"
            >
              <Send className="w-5 h-5" />
              <span className="hidden md:inline">发送</span>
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
    </div>
  );
}

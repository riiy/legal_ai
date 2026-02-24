/**
 * ChatThread — Shared chat interface component.
 *
 * Displays message bubbles with timestamps, read receipts,
 * and provides text input + file attachment capabilities.
 */

import { useState, useRef, useEffect } from 'react';
import {
  Send,
  Paperclip,
  FileText,
  CheckCheck,
  Check,
  ArrowLeft,
  Loader2,
  Download,
} from 'lucide-react';
import type { MessageData } from '../../types/messaging';
import { API_BASE } from '../../utils/api';

interface ChatThreadProps {
  messages: MessageData[];
  isLoading: boolean;
  currentUserId: string;
  currentUserType: 'user' | 'lawyer';
  partnerName: string;
  onSend: (content: string) => Promise<any>;
  onUpload: (file: File) => Promise<any>;
  onMarkAsRead: () => void;
  onBack?: () => void;
}

function formatMessageTime(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const isToday = date.toDateString() === now.toDateString();

  const time = date.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
  });
  if (isToday) return time;

  const yesterday = new Date(now);
  yesterday.setDate(yesterday.getDate() - 1);
  if (date.toDateString() === yesterday.toDateString()) return `昨天 ${time}`;

  return `${date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })} ${time}`;
}

function shouldShowTimestamp(messages: MessageData[], index: number): boolean {
  if (index === 0) return true;
  const prev = new Date(messages[index - 1].createdAt).getTime();
  const curr = new Date(messages[index].createdAt).getTime();
  return curr - prev > 300000; // 5 minutes gap
}

function formatFileSize(bytes: number | null): string {
  if (!bytes) return '';
  if (bytes < 1024) return `${bytes}B`;
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)}KB`;
  return `${(bytes / 1048576).toFixed(1)}MB`;
}

export function ChatThread({
  messages,
  isLoading,
  currentUserType,
  partnerName,
  onSend,
  onUpload,
  onMarkAsRead,
  onBack,
}: ChatThreadProps) {
  const [inputText, setInputText] = useState('');
  const [isSending, setIsSending] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length]);

  // Mark messages as read when viewing
  useEffect(() => {
    if (messages.length > 0) {
      onMarkAsRead();
    }
  }, [messages.length, onMarkAsRead]);

  const handleSend = async () => {
    const text = inputText.trim();
    if (!text || isSending) return;

    setInputText('');
    setIsSending(true);
    try {
      await onSend(text);
    } catch {
      setInputText(text); // Restore on failure
    } finally {
      setIsSending(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsSending(true);
    try {
      await onUpload(file);
    } catch (err) {
      console.error('File upload failed:', err);
    } finally {
      setIsSending(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const isMine = (msg: MessageData) => msg.senderType === currentUserType;

  const renderAttachment = (msg: MessageData) => {
    if (!msg.attachmentUrl) return null;
    const fullUrl = msg.attachmentUrl.startsWith('http')
      ? msg.attachmentUrl
      : `${API_BASE}${msg.attachmentUrl}`;

    if (msg.messageType === 'image') {
      return (
        <img
          src={fullUrl}
          alt={msg.attachmentName || '图片'}
          className="max-w-[240px] max-h-[240px] rounded-lg cursor-pointer hover:opacity-90 transition-opacity"
          onClick={() => window.open(fullUrl, '_blank')}
          loading="lazy"
        />
      );
    }

    return (
      <a
        href={fullUrl}
        target="_blank"
        rel="noopener noreferrer"
        className={`flex items-center gap-2 p-2.5 rounded-lg border transition-colors
          ${
            isMine(msg)
              ? 'border-white/20 hover:bg-white/10'
              : 'border-gray-200 hover:bg-gray-100'
          }`}
      >
        <FileText className="w-5 h-5 flex-shrink-0" />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium truncate">
            {msg.attachmentName || '文件'}
          </p>
          <p className="text-xs opacity-70">
            {formatFileSize(msg.attachmentSize)}
          </p>
        </div>
        <Download className="w-4 h-4 flex-shrink-0 opacity-60" />
      </a>
    );
  };

  const renderStatusIcon = (msg: MessageData) => {
    if (!isMine(msg)) return null;
    if (msg.status === 'read') {
      return <CheckCheck className="w-3.5 h-3.5 text-blue-400" />;
    }
    return <Check className="w-3.5 h-3.5 opacity-50" />;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-6 h-6 animate-spin text-blue-500" />
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-200 bg-white">
        {onBack && (
          <button
            onClick={onBack}
            className="p-1.5 -ml-1.5 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
        )}
        <div
          className={`w-9 h-9 rounded-full flex items-center justify-center text-white font-semibold text-sm
          ${
            currentUserType === 'user'
              ? 'bg-gradient-to-br from-emerald-500 to-emerald-600'
              : 'bg-gradient-to-br from-blue-500 to-blue-600'
          }`}
        >
          {partnerName.charAt(0)}
        </div>
        <div>
          <h3 className="font-semibold text-gray-900 text-sm">{partnerName}</h3>
          <p className="text-xs text-gray-500">
            {currentUserType === 'user' ? '律师' : '用户'}
          </p>
        </div>
      </div>

      {/* Messages Container */}
      <div
        ref={containerRef}
        className="flex-1 overflow-y-auto p-4 space-y-1 bg-gray-50"
      >
        {messages.length === 0 ? (
          <div className="text-center py-12">
            <MessageSquareIcon className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500 text-sm">开始对话吧</p>
          </div>
        ) : (
          messages.map((msg, index) => (
            <div key={msg.id}>
              {/* Timestamp divider */}
              {shouldShowTimestamp(messages, index) && (
                <div className="flex items-center justify-center my-4">
                  <span className="text-xs text-gray-400 bg-gray-100 px-3 py-1 rounded-full">
                    {formatMessageTime(msg.createdAt)}
                  </span>
                </div>
              )}

              {/* Message bubble */}
              <div
                className={`flex ${isMine(msg) ? 'justify-end' : 'justify-start'} mb-1`}
              >
                <div className={`max-w-[75%] group`}>
                  {/* Sender name for other party */}
                  {!isMine(msg) &&
                    index > 0 &&
                    messages[index - 1].senderType !== msg.senderType && (
                      <p className="text-xs text-gray-500 mb-1 ml-1">
                        {msg.senderName}
                      </p>
                    )}
                  {!isMine(msg) && index === 0 && (
                    <p className="text-xs text-gray-500 mb-1 ml-1">
                      {msg.senderName}
                    </p>
                  )}

                  <div
                    className={`px-3.5 py-2.5 rounded-2xl text-sm leading-relaxed
                      ${
                        isMine(msg)
                          ? 'bg-blue-600 text-white rounded-tr-md'
                          : 'bg-white text-gray-800 rounded-tl-md shadow-sm border border-gray-100'
                      }`}
                  >
                    {/* Text content */}
                    {msg.content && msg.messageType === 'text' && (
                      <p className="whitespace-pre-wrap break-words">
                        {msg.content}
                      </p>
                    )}

                    {/* Attachment */}
                    {renderAttachment(msg)}
                  </div>

                  {/* Status + time */}
                  <div
                    className={`flex items-center gap-1 mt-0.5 ${isMine(msg) ? 'justify-end' : 'justify-start'}`}
                  >
                    <span className="text-[10px] text-gray-400 opacity-0 group-hover:opacity-100 transition-opacity">
                      {new Date(msg.createdAt).toLocaleTimeString('zh-CN', {
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </span>
                    {renderStatusIcon(msg)}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="px-4 py-3 border-t border-gray-200 bg-white">
        <div className="flex items-end gap-2">
          {/* File attachment button */}
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isSending}
            className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-50"
            title="发送文件"
          >
            <Paperclip className="w-5 h-5" />
          </button>
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            onChange={handleFileSelect}
            accept=".jpg,.jpeg,.png,.gif,.webp,.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv,.zip,.rar"
          />

          {/* Text input */}
          <div className="flex-1 relative">
            <textarea
              value={inputText}
              onChange={e => setInputText(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="输入消息..."
              rows={1}
              className="w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent max-h-32 overflow-y-auto bg-gray-50"
              style={{ height: 'auto', minHeight: '40px' }}
              disabled={isSending}
            />
          </div>

          {/* Send button */}
          <button
            onClick={handleSend}
            disabled={!inputText.trim() || isSending}
            className="p-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed flex-shrink-0"
          >
            {isSending ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

// Simple inline icon since we're using lucide but need MessageSquare here
function MessageSquareIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
    </svg>
  );
}

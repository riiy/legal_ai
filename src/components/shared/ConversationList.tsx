/**
 * ConversationList — Shared component for user and lawyer messaging.
 *
 * Displays a list of conversations with avatars, last message preview,
 * unread badges, and timestamps.
 */

import { useState } from 'react';
import { MessageSquare, Search, ChevronRight } from 'lucide-react';
import type { ConversationData } from '../../types/messaging';

interface ConversationListProps {
  conversations: ConversationData[];
  isLoading: boolean;
  role: 'user' | 'lawyer';
  selectedId?: string | null;
  onSelect: (conversation: ConversationData) => void;
  onSearch?: (query: string) => void;
}

function formatTime(dateStr: string | null): string {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();

  if (diff < 60000) return '刚刚';
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`;
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`;
  if (diff < 604800000) return `${Math.floor(diff / 86400000)}天前`;
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' });
}

export function ConversationList({
  conversations,
  isLoading,
  role,
  selectedId,
  onSelect,
  onSearch,
}: ConversationListProps) {
  const [searchQuery, setSearchQuery] = useState('');

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (onSearch && searchQuery.trim()) {
      onSearch(searchQuery.trim());
    }
  };

  const getDisplayName = (conv: ConversationData) => {
    return role === 'user' ? conv.lawyerName : conv.userName;
  };

  const getInitial = (conv: ConversationData) => {
    const name = getDisplayName(conv);
    return name ? name.charAt(0) : '?';
  };

  const getPreview = (conv: ConversationData) => {
    if (!conv.lastMessage) return '暂无消息';
    if (conv.lastMessage.messageType === 'image') return '[图片]';
    if (conv.lastMessage.messageType === 'file')
      return `[文件] ${conv.lastMessage.attachmentName || ''}`;
    return conv.lastMessage.content || '';
  };

  if (isLoading) {
    return (
      <div className="space-y-3">
        {Array.from({ length: 3 }).map((_, i) => (
          <div
            key={i}
            className="animate-pulse flex items-center gap-3 p-4 rounded-lg bg-gray-50"
          >
            <div className="w-12 h-12 bg-gray-200 rounded-full" />
            <div className="flex-1 space-y-2">
              <div className="h-4 bg-gray-200 rounded w-1/3" />
              <div className="h-3 bg-gray-200 rounded w-2/3" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="flex flex-col">
      {/* Search Bar */}
      {onSearch && (
        <form onSubmit={handleSearchSubmit} className="mb-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              placeholder="搜索消息..."
              className="w-full pl-10 pr-4 py-2.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-gray-50"
            />
          </div>
        </form>
      )}

      {/* Conversation List */}
      {conversations.length === 0 ? (
        <div className="text-center py-12">
          <MessageSquare className="w-12 h-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500 text-sm">暂无对话</p>
          <p className="text-gray-400 text-xs mt-1">
            {role === 'lawyer'
              ? '解锁案件联系方式后可发起对话'
              : '律师联系您后将在这里显示'}
          </p>
        </div>
      ) : (
        <div className="space-y-1">
          {conversations.map(conv => (
            <button
              key={conv.id}
              onClick={() => onSelect(conv)}
              className={`w-full flex items-center gap-3 p-3.5 rounded-xl text-left transition-all duration-150
                ${
                  selectedId === conv.id
                    ? 'bg-blue-50 border border-blue-200 shadow-sm'
                    : 'hover:bg-gray-50 border border-transparent'
                }`}
            >
              {/* Avatar */}
              <div
                className={`w-11 h-11 rounded-full flex items-center justify-center text-white font-semibold text-sm flex-shrink-0
                ${
                  role === 'user'
                    ? 'bg-gradient-to-br from-emerald-500 to-emerald-600'
                    : 'bg-gradient-to-br from-blue-500 to-blue-600'
                }`}
              >
                {getInitial(conv)}
              </div>

              {/* Content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between mb-0.5">
                  <span className="font-medium text-gray-900 text-sm truncate">
                    {getDisplayName(conv)}
                  </span>
                  <span className="text-xs text-gray-400 flex-shrink-0 ml-2">
                    {formatTime(conv.lastMessageAt)}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <p className="text-xs text-gray-500 truncate pr-2">
                    {getPreview(conv)}
                  </p>
                  {conv.unreadCount > 0 && (
                    <span className="flex-shrink-0 min-w-[20px] h-5 bg-red-500 text-white text-xs font-medium rounded-full flex items-center justify-center px-1.5">
                      {conv.unreadCount > 99 ? '99+' : conv.unreadCount}
                    </span>
                  )}
                </div>
              </div>

              <ChevronRight className="w-4 h-4 text-gray-300 flex-shrink-0" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

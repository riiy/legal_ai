/**
 * Messaging hooks for conversations and chat.
 *
 * Provides polling-based real-time updates for messages and conversations.
 * Handles snake_case → camelCase mapping from the backend API.
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import { API_BASE } from '../utils/api';
import type { ConversationData, MessageData } from '../types/messaging';

// ---- API response types (snake_case from backend) ----

interface RawMessage {
  id: string;
  conversation_id: string;
  sender_type: string;
  sender_id: string;
  sender_name: string;
  content: string | null;
  message_type: string;
  attachment_url: string | null;
  attachment_name: string | null;
  attachment_size: number | null;
  status: string;
  read_at: string | null;
  created_at: string;
}

interface RawConversation {
  id: string;
  case_id: string;
  user_id: string;
  lawyer_id: string;
  user_name: string;
  lawyer_name: string;
  status: string;
  last_message: RawMessage | null;
  unread_count: number;
  last_message_at: string | null;
  created_at: string;
}

// ---- Mappers ----

function mapMessage(raw: RawMessage): MessageData {
  return {
    id: raw.id,
    conversationId: raw.conversation_id,
    senderType: raw.sender_type as 'user' | 'lawyer',
    senderId: raw.sender_id,
    senderName: raw.sender_name,
    content: raw.content,
    messageType: raw.message_type as 'text' | 'image' | 'file',
    attachmentUrl: raw.attachment_url,
    attachmentName: raw.attachment_name,
    attachmentSize: raw.attachment_size,
    status: raw.status as 'sent' | 'delivered' | 'read',
    readAt: raw.read_at,
    createdAt: raw.created_at,
  };
}

function mapConversation(raw: RawConversation): ConversationData {
  return {
    id: raw.id,
    caseId: raw.case_id,
    userId: raw.user_id,
    lawyerId: raw.lawyer_id,
    userName: raw.user_name,
    lawyerName: raw.lawyer_name,
    status: raw.status as 'active' | 'archived' | 'closed',
    lastMessage: raw.last_message ? mapMessage(raw.last_message) : null,
    unreadCount: raw.unread_count,
    lastMessageAt: raw.last_message_at,
    createdAt: raw.created_at,
  };
}

// ---- Hooks ----

/**
 * Hook to manage conversation list with auto-polling.
 */
export function useConversations(
  role: 'user' | 'lawyer',
  accessToken: string | null,
) {
  const [conversations, setConversations] = useState<ConversationData[]>([]);
  const [totalUnread, setTotalUnread] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchConversations = useCallback(async () => {
    if (!accessToken) return;

    try {
      const resp = await fetch(
        `${API_BASE}/api/messages/${role}/conversations`,
        {
          headers: { Authorization: `Bearer ${accessToken}` },
        },
      );
      if (!resp.ok) throw new Error('获取对话列表失败');
      const data = await resp.json();
      setConversations(
        (data.conversations || []).map((c: RawConversation) =>
          mapConversation(c),
        ),
      );
      setTotalUnread(data.total_unread || 0);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch conversations:', err);
      setError(err instanceof Error ? err.message : '获取对话列表失败');
    }
  }, [accessToken, role]);

  useEffect(() => {
    if (!accessToken) return;

    setIsLoading(true);
    fetchConversations().finally(() => setIsLoading(false));

    // Poll every 15 seconds
    const interval = setInterval(fetchConversations, 15000);
    return () => clearInterval(interval);
  }, [accessToken, fetchConversations]);

  const createConversation = async (
    caseId: string,
  ): Promise<ConversationData | null> => {
    if (!accessToken || role !== 'lawyer') return null;
    try {
      const resp = await fetch(
        `${API_BASE}/api/messages/lawyer/conversations`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${accessToken}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ case_id: caseId }),
        },
      );
      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.detail || '创建对话失败');
      }
      const raw = await resp.json();
      const conv = mapConversation(raw);
      setConversations(prev => [conv, ...prev]);
      return conv;
    } catch (err) {
      console.error('Failed to create conversation:', err);
      throw err;
    }
  };

  return {
    conversations,
    totalUnread,
    isLoading,
    error,
    fetchConversations,
    createConversation,
  };
}

/**
 * Hook to manage chat messages within a conversation.
 * Polls every 5 seconds for new messages.
 */
export function useChat(
  conversationId: string | null,
  role: 'user' | 'lawyer',
  accessToken: string | null,
) {
  const [messages, setMessages] = useState<MessageData[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const lastMessageIdRef = useRef<string | null>(null);

  const fetchMessages = useCallback(
    async (since?: string) => {
      if (!accessToken || !conversationId) return;

      const params = new URLSearchParams();
      if (since) params.set('since', since);

      try {
        const resp = await fetch(
          `${API_BASE}/api/messages/${role}/conversations/${conversationId}/messages?${params}`,
          { headers: { Authorization: `Bearer ${accessToken}` } },
        );
        if (!resp.ok) throw new Error('获取消息失败');
        const data = await resp.json();
        const newMsgs = (data.messages || []).map((m: RawMessage) =>
          mapMessage(m),
        );

        if (since) {
          // Polling: append new messages
          if (newMsgs.length > 0) {
            setMessages(prev => [...prev, ...newMsgs]);
            lastMessageIdRef.current = newMsgs[newMsgs.length - 1].id;
          }
        } else {
          // Initial load
          setMessages(newMsgs);
          if (newMsgs.length > 0) {
            lastMessageIdRef.current = newMsgs[newMsgs.length - 1].id;
          }
        }
        setError(null);
      } catch (err) {
        console.error('Failed to fetch messages:', err);
        setError(err instanceof Error ? err.message : '获取消息失败');
      }
    },
    [accessToken, conversationId, role],
  );

  // Initial load
  useEffect(() => {
    if (!accessToken || !conversationId) {
      setMessages([]);
      lastMessageIdRef.current = null;
      return;
    }

    setIsLoading(true);
    fetchMessages().finally(() => setIsLoading(false));
  }, [accessToken, conversationId, fetchMessages]);

  // Polling for new messages
  useEffect(() => {
    if (!accessToken || !conversationId) return;

    const interval = setInterval(() => {
      if (lastMessageIdRef.current) {
        fetchMessages(lastMessageIdRef.current);
      }
    }, 5000);

    return () => clearInterval(interval);
  }, [accessToken, conversationId, fetchMessages]);

  const sendMessage = async (content: string): Promise<MessageData | null> => {
    if (!accessToken || !conversationId) return null;

    try {
      const resp = await fetch(
        `${API_BASE}/api/messages/${role}/conversations/${conversationId}/messages`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${accessToken}`,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ content, message_type: 'text' }),
        },
      );
      if (!resp.ok) throw new Error('发送消息失败');
      const raw = await resp.json();
      const msg = mapMessage(raw);
      setMessages(prev => [...prev, msg]);
      lastMessageIdRef.current = msg.id;
      return msg;
    } catch (err) {
      console.error('Failed to send message:', err);
      throw err;
    }
  };

  const uploadFile = async (file: File): Promise<MessageData | null> => {
    if (!accessToken || !conversationId) return null;

    const formData = new FormData();
    formData.append('file', file);

    try {
      const resp = await fetch(
        `${API_BASE}/api/messages/${role}/conversations/${conversationId}/messages/upload`,
        {
          method: 'POST',
          headers: { Authorization: `Bearer ${accessToken}` },
          body: formData,
        },
      );
      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.detail || '上传文件失败');
      }
      const raw = await resp.json();
      const msg = mapMessage(raw);
      setMessages(prev => [...prev, msg]);
      lastMessageIdRef.current = msg.id;
      return msg;
    } catch (err) {
      console.error('Failed to upload file:', err);
      throw err;
    }
  };

  const markAsRead = async () => {
    if (!accessToken || !conversationId) return;
    try {
      await fetch(
        `${API_BASE}/api/messages/${role}/conversations/${conversationId}/read`,
        {
          method: 'PUT',
          headers: { Authorization: `Bearer ${accessToken}` },
        },
      );
    } catch (err) {
      console.error('Failed to mark as read:', err);
    }
  };

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    uploadFile,
    markAsRead,
    refresh: () => fetchMessages(),
  };
}

/**
 * Lightweight hook for unread badge count.
 * Polls every 30 seconds.
 */
export function useUnreadCount(
  role: 'user' | 'lawyer',
  accessToken: string | null,
) {
  const [unreadCount, setUnreadCount] = useState(0);

  const fetchCount = useCallback(async () => {
    if (!accessToken) return;
    try {
      const resp = await fetch(
        `${API_BASE}/api/messages/${role}/unread-count`,
        {
          headers: { Authorization: `Bearer ${accessToken}` },
        },
      );
      if (!resp.ok) return;
      const data = await resp.json();
      setUnreadCount(data.total_unread || 0);
    } catch {
      // Silently fail for badge count
    }
  }, [accessToken, role]);

  useEffect(() => {
    if (!accessToken) return;
    fetchCount();
    const interval = setInterval(fetchCount, 30000);
    return () => clearInterval(interval);
  }, [accessToken, fetchCount]);

  return unreadCount;
}

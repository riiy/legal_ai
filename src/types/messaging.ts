/**
 * Messaging system TypeScript types.
 * Mirrors backend Pydantic schemas (camelCase convention).
 */

export interface MessageData {
  id: string;
  conversationId: string;
  senderType: 'user' | 'lawyer';
  senderId: string;
  senderName: string;
  content: string | null;
  messageType: 'text' | 'image' | 'file';
  attachmentUrl: string | null;
  attachmentName: string | null;
  attachmentSize: number | null;
  status: 'sent' | 'delivered' | 'read';
  readAt: string | null;
  createdAt: string;
}

export interface ConversationData {
  id: string;
  caseId: string;
  userId: string;
  lawyerId: string;
  userName: string;
  lawyerName: string;
  status: 'active' | 'archived' | 'closed';
  lastMessage: MessageData | null;
  unreadCount: number;
  lastMessageAt: string | null;
  createdAt: string;
}

export interface ConversationListResponse {
  conversations: ConversationData[];
  totalUnread: number;
}

export interface MessagesListResponse {
  messages: MessageData[];
  hasMore: boolean;
}

export interface UnreadCountResponse {
  totalUnread: number;
}

import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';

export interface LawyerBriefInfo {
  id: string;
  name: string;
  law_firm: string;
  phone?: string | null;
  specialties?: string[] | null;
}

export interface CaseProgressStatus {
  status:
    | 'pending'
    | 'accepted'
    | 'rejected'
    | 'cancelled'
    | 'completed'
    | 'in_progress';
  status_label: string;
  status_description: string;
  current_lawyer?: LawyerBriefInfo | null;
  contacted_lawyers_count: number;
  accepted_lawyers_count: number;
  milestones_count: number;
  upcoming_milestones_count: number;
  unread_notifications_count: number;
}

export interface Milestone {
  id: string;
  case_id: string;
  case_lawyer_relation_id?: string | null;
  title: string;
  description?: string | null;
  milestone_type:
    | 'deadline'
    | 'hearing'
    | 'meeting'
    | 'document'
    | 'communication'
    | 'status_change'
    | 'other';
  due_date?: string | null;
  completed_at?: string | null;
  is_completed: boolean;
  is_reminder_sent: boolean;
  created_by: 'user' | 'lawyer' | 'system';
  created_by_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface Notification {
  id: string;
  case_id: string;
  case_lawyer_relation_id?: string | null;
  user_id: string;
  user_type: 'user' | 'lawyer';
  event_type: string;
  title: string;
  message: string;
  metadata?: Record<string, unknown> | null;
  is_read: boolean;
  read_at?: string | null;
  sent_via_push: boolean;
  sent_via_email: boolean;
  sent_via_sms: boolean;
  created_at: string;
}

export interface CaseRelation {
  id: string;
  case_id: string;
  lawyer_id: string;
  user_id: string;
  status:
    | 'pending'
    | 'accepted'
    | 'rejected'
    | 'cancelled'
    | 'completed'
    | 'in_progress';
  role: 'primary' | 'consulting';
  request_message?: string | null;
  requested_at: string;
  responded_at?: string | null;
  accepted_at?: string | null;
  completed_at?: string | null;
  rejection_reason?: string | null;
  cancellation_reason?: string | null;
  cancelled_by?: string | null;
  lawyer_name?: string;
  lawyer_firm?: string;
  user_name?: string;
}

export interface CaseProgressData {
  case_id: string;
  case_title?: string | null;
  case_status: string;
  progress_status: CaseProgressStatus;
  relations: CaseRelation[];
  milestones: Milestone[];
  recent_notifications: Notification[];
}

export function useCaseProgress(accessToken: string | null) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getCaseProgress = useCallback(
    async (caseId: string): Promise<CaseProgressData | null> => {
      if (!accessToken) return null;

      setLoading(true);
      setError(null);

      try {
        const response = await fetch(
          `${API_BASE}/api/case-progress/case/${caseId}/progress`,
          {
            headers: {
              Authorization: `Bearer ${accessToken}`,
            },
          },
        );

        if (!response.ok) {
          if (response.status === 404) {
            return null;
          }
          throw new Error('获取案件进度失败');
        }

        const data = await response.json();
        return data;
      } catch (err) {
        setError(err instanceof Error ? err.message : '未知错误');
        return null;
      } finally {
        setLoading(false);
      }
    },
    [accessToken],
  );

  const contactLawyer = useCallback(
    async (
      caseId: string,
      lawyerId: string,
      message?: string,
    ): Promise<{ success: boolean; relation_id: string }> => {
      if (!accessToken) throw new Error('未登录');

      const response = await fetch(
        `${API_BASE}/api/case-progress/contact-lawyer`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${accessToken}`,
          },
          body: JSON.stringify({
            case_id: caseId,
            lawyer_id: lawyerId,
            message: message || null,
          }),
        },
      );

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '联系律师失败');
      }

      return response.json();
    },
    [accessToken],
  );

  const getNotifications = useCallback(
    async (
      unreadOnly = false,
      limit = 50,
    ): Promise<{
      notifications: Notification[];
      unread_count: number;
    } | null> => {
      if (!accessToken) return null;

      try {
        const response = await fetch(
          `${API_BASE}/api/case-progress/notifications?unread_only=${unreadOnly}&limit=${limit}`,
          {
            headers: {
              Authorization: `Bearer ${accessToken}`,
            },
          },
        );

        if (!response.ok) {
          throw new Error('获取通知失败');
        }

        return response.json();
      } catch (err) {
        console.error('Failed to get notifications:', err);
        return null;
      }
    },
    [accessToken],
  );

  const markNotificationsAsRead = useCallback(
    async (notificationIds?: string[]): Promise<number> => {
      if (!accessToken) return 0;

      try {
        const response = await fetch(
          `${API_BASE}/api/case-progress/notifications/read`,
          {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
              Authorization: `Bearer ${accessToken}`,
            },
            body: JSON.stringify({
              notification_ids: notificationIds || null,
            }),
          },
        );

        if (!response.ok) {
          throw new Error('标记已读失败');
        }

        const data = await response.json();
        return data.marked_count;
      } catch (err) {
        console.error('Failed to mark notifications as read:', err);
        return 0;
      }
    },
    [accessToken],
  );

  const completeMilestone = useCallback(
    async (milestoneId: string): Promise<void> => {
      if (!accessToken) throw new Error('未登录');

      const response = await fetch(
        `${API_BASE}/api/case-progress/lawyer/milestones/${milestoneId}/complete`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${accessToken}`,
          },
        },
      );

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || '标记里程碑失败');
      }

      return response.json();
    },
    [accessToken],
  );

  return {
    getCaseProgress,
    contactLawyer,
    getNotifications,
    markNotificationsAsRead,
    completeMilestone,
    loading,
    error,
  };
}

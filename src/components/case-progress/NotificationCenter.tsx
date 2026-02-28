import { useState } from 'react';
import {
  Bell,
  Mail,
  Smartphone,
  X,
  AlertCircle,
  Clock,
  CheckCircle,
  XCircle,
} from 'lucide-react';

interface Notification {
  id: string;
  case_id: string;
  event_type: string;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
  sent_via_push: boolean;
  sent_via_email: boolean;
  sent_via_sms: boolean;
}

interface NotificationCenterProps {
  notifications: Notification[];
  unreadCount: number;
  onMarkAsRead: (ids?: string[]) => Promise<void>;
  onNavigateToCase: (caseId: string) => void;
  onClose?: () => void;
}

const eventIconConfig: Record<
  string,
  { icon: React.ElementType; color: string }
> = {
  status_change: { icon: Clock, color: 'text-blue-600' },
  lawyer_response: { icon: Bell, color: 'text-amber-600' },
  case_accepted: { icon: CheckCircle, color: 'text-green-600' },
  case_rejected: { icon: XCircle, color: 'text-red-600' },
  milestone_created: { icon: Bell, color: 'text-indigo-600' },
  milestone_completed: { icon: CheckCircle, color: 'text-green-600' },
  deadline_approaching: { icon: AlertCircle, color: 'text-red-600' },
  document_uploaded: { icon: Bell, color: 'text-purple-600' },
  new_message: { icon: Bell, color: 'text-blue-600' },
};

function formatRelativeTime(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return '刚刚';
  if (diffMins < 60) return `${diffMins}分钟前`;
  if (diffHours < 24) return `${diffHours}小时前`;
  if (diffDays < 7) return `${diffDays}天前`;
  return date.toLocaleDateString('zh-CN');
}

export function NotificationCenter({
  notifications,
  unreadCount,
  onMarkAsRead,
  onNavigateToCase,
  onClose,
}: NotificationCenterProps) {
  const [isSelecting, setIsSelecting] = useState(false);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  const handleToggleSelect = (id: string) => {
    setSelectedIds(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id],
    );
  };

  const handleBulkMarkAsRead = async () => {
    await onMarkAsRead(selectedIds);
    setSelectedIds([]);
    setIsSelecting(false);
  };

  const handleMarkAllAsRead = async () => {
    await onMarkAsRead();
    setSelectedIds([]);
    setIsSelecting(false);
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Bell className="w-5 h-5 text-gray-600" />
          <h3 className="font-semibold text-gray-900">通知中心</h3>
          {unreadCount > 0 && (
            <span className="px-2 py-0.5 bg-red-500 text-white text-xs rounded-full">
              {unreadCount}
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {notifications.length > 0 && (
            <>
              {!isSelecting ? (
                <>
                  <button
                    onClick={handleMarkAllAsRead}
                    className="text-sm text-blue-600 hover:text-blue-700 font-medium"
                  >
                    全部标记为已读
                  </button>
                  <button
                    onClick={() => setIsSelecting(true)}
                    className="text-sm text-gray-600 hover:text-gray-700"
                  >
                    选择
                  </button>
                </>
              ) : (
                <>
                  <button
                    onClick={handleBulkMarkAsRead}
                    disabled={selectedIds.length === 0}
                    className="text-sm text-blue-600 hover:text-blue-700 font-medium disabled:opacity-50"
                  >
                    标记已读 ({selectedIds.length})
                  </button>
                  <button
                    onClick={() => {
                      setIsSelecting(false);
                      setSelectedIds([]);
                    }}
                    className="text-sm text-gray-600 hover:text-gray-700"
                  >
                    取消
                  </button>
                </>
              )}
            </>
          )}
          {onClose && (
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="w-5 h-5" />
            </button>
          )}
        </div>
      </div>

      {/* Notifications List */}
      <div className="divide-y divide-gray-100 max-h-[600px] overflow-y-auto">
        {notifications.length === 0 ? (
          <div className="p-8 text-center">
            <Bell className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">暂无通知</p>
          </div>
        ) : (
          notifications.map(notification => {
            const IconConfig =
              eventIconConfig[notification.event_type] ||
              eventIconConfig.status_change;
            const Icon = IconConfig.icon;

            return (
              <div
                key={notification.id}
                onClick={() => onNavigateToCase(notification.case_id)}
                className={`p-4 hover:bg-gray-50 cursor-pointer transition-colors ${
                  !notification.is_read ? 'bg-blue-50/50' : ''
                }`}
              >
                <div className="flex items-start gap-3">
                  {/* Select checkbox */}
                  {isSelecting && (
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(notification.id)}
                      onChange={() => handleToggleSelect(notification.id)}
                      className="mt-1 w-4 h-4 text-blue-600 rounded border-gray-300 focus:ring-blue-500"
                      onClick={e => e.stopPropagation()}
                    />
                  )}

                  {/* Icon */}
                  <div className={`p-2 rounded-lg bg-gray-100 flex-shrink-0`}>
                    <Icon className={`w-4 h-4 ${IconConfig.color}`} />
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <h4
                        className={`font-medium text-gray-900 ${!notification.is_read ? 'text-blue-600' : ''}`}
                      >
                        {notification.title}
                      </h4>
                      {!notification.is_read && (
                        <span className="w-2 h-2 bg-blue-600 rounded-full flex-shrink-0 mt-2" />
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                      {notification.message}
                    </p>

                    <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
                      <span>{formatRelativeTime(notification.created_at)}</span>
                      <div className="flex items-center gap-1">
                        {notification.sent_via_push && (
                          <Bell className="w-3 h-3" />
                        )}
                        {notification.sent_via_email && (
                          <Mail className="w-3 h-3" />
                        )}
                        {notification.sent_via_sms && (
                          <Smartphone className="w-3 h-3" />
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

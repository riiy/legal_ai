import { useState, useEffect } from 'react';
import {
  FileText,
  Bell,
  Clock,
  CheckCircle,
  AlertCircle,
  MessageCircle,
} from 'lucide-react';
import { useLawyerAuth } from '../../contexts/LawyerAuthContext';
import { CaseTimeline } from '../../components/case-progress/CaseTimeline';
import { NotificationCenter } from '../../components/case-progress/NotificationCenter';
import {
  useCaseProgress,
  CaseProgressData,
  Milestone,
  Notification,
} from '../../hooks/useCaseProgress';
import { toast } from 'sonner';

interface LawyerCaseProgressProps {
  onViewCaseDetail?: (caseId: string) => void;
}

interface CaseProgressWithTitle extends CaseProgressData {
  caseTitle: string;
  caseStatus: string;
  createdAt: string;
}

export function LawyerCaseProgress({
  onViewCaseDetail,
}: LawyerCaseProgressProps) {
  const { session } = useLawyerAuth();
  const {
    getCaseProgress,
    getNotifications,
    markNotificationsAsRead,
    completeMilestone,
  } = useCaseProgress(session?.access_token ?? null);
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null);
  const [progressData, setProgressData] =
    useState<CaseProgressWithTitle | null>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);
  const [caseList, setCaseList] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Load lawyer's cases on mount
  useEffect(() => {
    loadLawyerCases();
  }, []);

  // Load notifications on mount
  useEffect(() => {
    loadNotifications();
  }, []);

  // Load case progress when selected case changes
  useEffect(() => {
    if (selectedCaseId) {
      loadCaseProgress(selectedCaseId);
    }
  }, [selectedCaseId]);

  const loadLawyerCases = async () => {
    try {
      const response = await fetch('/api/case-progress/lawyer/relations', {
        headers: {
          Authorization: `Bearer ${session?.access_token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setCaseList(data.relations || []);

        // Auto-select first case if available
        if (data.relations?.length > 0 && !selectedCaseId) {
          setSelectedCaseId(data.relations[0].case_id);
        }
      }
    } catch (error) {
      console.error('Failed to load lawyer cases:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadCaseProgress = async (caseId: string) => {
    try {
      const progress = await getCaseProgress(caseId);
      if (progress) {
        const caseInfo = caseList.find(c => c.case_id === caseId);
        setProgressData({
          ...progress,
          caseTitle: progress.case_title || '未命名案件',
          caseStatus: progress.case_status,
          createdAt: caseInfo?.requested_at || new Date().toISOString(),
        });
      }
    } catch (error) {
      console.error('Failed to load case progress:', error);
    }
  };

  const loadNotifications = async () => {
    const result = await getNotifications(false, 20);
    if (result) {
      setNotifications(result.notifications);
      setUnreadCount(result.unread_count);
    }
  };

  const handleMarkNotificationsRead = async (ids?: string[]) => {
    await markNotificationsAsRead(ids ?? undefined);
    await loadNotifications();
  };

  const handleCreateMilestone = async (
    caseId: string,
    title: string,
    description?: string,
    milestoneType?: string,
  ) => {
    try {
      const response = await fetch(
        `/api/case-progress/lawyer/cases/${caseId}/milestones`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${session?.access_token}`,
          },
          body: JSON.stringify({
            title,
            description: description || null,
            milestone_type: milestoneType || 'other',
          }),
        },
      );

      if (response.ok) {
        toast.success('里程碑创建成功');
        if (selectedCaseId) {
          loadCaseProgress(selectedCaseId);
        }
      } else {
        const error = await response.json();
        toast.error(error.detail || '创建失败');
      }
    } catch (error) {
      console.error('Failed to create milestone:', error);
      toast.error('创建失败');
    }
  };

  const getStatusBadge = (status: string) => {
    const config: Record<string, { color: string; label: string }> = {
      pending: { color: 'bg-amber-100 text-amber-700', label: '待受理' },
      accepted: { color: 'bg-green-100 text-green-700', label: '已受理' },
      rejected: { color: 'bg-red-100 text-red-700', label: '已拒绝' },
      cancelled: { color: 'bg-gray-100 text-gray-700', label: '已取消' },
      in_progress: { color: 'bg-blue-100 text-blue-700', label: '进行中' },
      completed: { color: 'bg-indigo-100 text-indigo-700', label: '已完成' },
    };
    const { color, label } = config[status] || config.pending;
    return (
      <span className={`text-xs px-2 py-1 rounded ${color}`}>{label}</span>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header with Notifications */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-gray-900">案件进度追踪</h2>
          <p className="text-sm text-gray-500 mt-1">
            管理受理案件的进度、里程碑和客户通知
          </p>
        </div>
        <button
          onClick={() => setShowNotifications(!showNotifications)}
          className="relative px-4 py-2 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2"
        >
          <Bell className="w-5 h-5 text-gray-600" />
          <span className="text-sm text-gray-700">通知</span>
          {unreadCount > 0 && (
            <span className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
              {unreadCount}
            </span>
          )}
        </button>
      </div>

      {/* Notifications Panel */}
      {showNotifications && (
        <NotificationCenter
          notifications={notifications}
          unreadCount={unreadCount}
          onMarkAsRead={handleMarkNotificationsRead}
          onNavigateToCase={caseId => setSelectedCaseId(caseId)}
          onClose={() => setShowNotifications(false)}
        />
      )}

      {/* Case Selection */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h3 className="font-semibold text-gray-900 flex items-center gap-2">
            <FileText className="w-5 h-5" />
            我的案件
          </h3>
        </div>
        <div className="divide-y divide-gray-200">
          {loading ? (
            <div className="p-8 text-center">
              <Clock className="w-8 h-8 text-gray-300 mx-auto mb-3 animate-spin" />
              <p className="text-gray-500">加载中...</p>
            </div>
          ) : caseList.length === 0 ? (
            <div className="p-8 text-center">
              <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500">暂无受理案件</p>
              <p className="text-sm text-gray-400 mt-1">
                用户联系后，案件将出现在这里
              </p>
            </div>
          ) : (
            caseList.map(relation => (
              <div
                key={relation.id}
                onClick={() => setSelectedCaseId(relation.case_id)}
                className={`p-4 cursor-pointer transition-colors ${
                  selectedCaseId === relation.case_id
                    ? 'bg-indigo-50 border-l-4 border-indigo-600'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <h4 className="font-medium text-gray-900">
                      {relation.case?.analysis?.title ||
                        relation.case?.analysis?.summary?.slice(0, 50) +
                          '...' ||
                        '未命名案件'}
                    </h4>
                    <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
                      <span>
                        联系于{' '}
                        {new Date(relation.requested_at).toLocaleDateString(
                          'zh-CN',
                        )}
                      </span>
                      {getStatusBadge(relation.status)}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {relation.status === 'in_progress' && (
                      <MessageCircle
                        onClick={e => {
                          e.stopPropagation();
                          onViewCaseDetail?.(relation.case_id);
                        }}
                        className="w-5 h-5 text-blue-600 hover:text-blue-700 cursor-pointer"
                      />
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Case Progress Detail */}
      {selectedCaseId && progressData && (
        <>
          {/* Progress Status Card */}
          <div
            className={`rounded-xl border p-6 ${
              progressData.progress_status.status === 'completed'
                ? 'bg-green-50 border-green-200'
                : progressData.progress_status.status === 'in_progress'
                  ? 'bg-blue-50 border-blue-200'
                  : 'bg-amber-50 border-amber-200'
            }`}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-white">
                  <CheckCircle
                    className={`w-6 h-6 ${
                      progressData.progress_status.status === 'completed'
                        ? 'text-green-600'
                        : progressData.progress_status.status === 'in_progress'
                          ? 'text-blue-600'
                          : 'text-amber-600'
                    }`}
                  />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">案件进度</h3>
                  <p className="text-sm text-gray-500">
                    {progressData.progress_status.status_description}
                  </p>
                </div>
              </div>
              <span
                className={`px-3 py-1 rounded-full text-sm font-medium ${
                  progressData.progress_status.status === 'completed'
                    ? 'bg-green-100 text-green-700 border-green-200'
                    : progressData.progress_status.status === 'in_progress'
                      ? 'bg-blue-100 text-blue-700 border-blue-200'
                      : 'bg-amber-100 text-amber-700 border-amber-200'
                }`}
              >
                {progressData.progress_status.status_label}
              </span>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-3">
              <div className="bg-white rounded-lg p-3 text-center border border-gray-100">
                <div className="text-lg font-semibold text-gray-900">
                  {progressData.progress_status.milestones_count}
                </div>
                <div className="text-xs text-gray-500">里程碑</div>
              </div>
              <div className="bg-white rounded-lg p-3 text-center border border-gray-100">
                <div className="text-lg font-semibold text-amber-600">
                  {progressData.progress_status.upcoming_milestones_count}
                </div>
                <div className="text-xs text-gray-500">待完成</div>
              </div>
              <div className="bg-white rounded-lg p-3 text-center border border-gray-100 relative">
                <div className="text-lg font-semibold text-gray-900">
                  {progressData.progress_status.unread_notifications_count}
                </div>
                <div className="text-xs text-gray-500">未读通知</div>
              </div>
            </div>
          </div>

          {/* Milestone Management */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Timeline */}
            <CaseTimeline
              milestones={progressData.milestones as unknown as Milestone[]}
              onComplete={async (milestoneId: string) => {
                try {
                  await completeMilestone(milestoneId);
                  toast.success('里程碑已标记为完成');
                  if (selectedCaseId) {
                    loadCaseProgress(selectedCaseId);
                  }
                } catch (error) {
                  toast.error('标记失败');
                }
              }}
            />

            {/* Add Milestone Form */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="font-semibold text-gray-900 mb-4">添加里程碑</h3>
              <AddMilestoneForm
                onSubmit={(title, description, type) =>
                  handleCreateMilestone(
                    selectedCaseId,
                    title,
                    description,
                    type,
                  )
                }
              />

              {/* Recent Activity */}
              <div className="mt-6 pt-6 border-t">
                <h4 className="font-medium text-gray-700 mb-3">最近动态</h4>
                <div className="space-y-2">
                  {progressData.recent_notifications
                    .slice(0, 3)
                    .map(notification => (
                      <div
                        key={notification.id}
                        className="flex items-start gap-2 text-sm"
                      >
                        <Bell className="w-4 h-4 text-gray-400 mt-0.5 flex-shrink-0" />
                        <div>
                          <p className="text-gray-700">{notification.title}</p>
                          <p className="text-xs text-gray-500">
                            {new Date(notification.created_at).toLocaleString(
                              'zh-CN',
                            )}
                          </p>
                        </div>
                      </div>
                    ))}
                  {progressData.recent_notifications.length === 0 && (
                    <p className="text-sm text-gray-400 text-center py-4">
                      暂无动态
                    </p>
                  )}
                </div>
              </div>
            </div>
          </div>
        </>
      )}

      {!selectedCaseId && caseList.length > 0 && (
        <div className="text-center py-12 bg-white rounded-xl border border-gray-200">
          <AlertCircle className="w-12 h-12 text-indigo-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            选择一个案件开始管理
          </h3>
          <p className="text-gray-500">
            从上方列表中选择一个案件，查看详细的进度信息
          </p>
        </div>
      )}
    </div>
  );
}

// Add Milestone Form Component
interface AddMilestoneFormProps {
  onSubmit: (title: string, description?: string, type?: string) => void;
}

function AddMilestoneForm({ onSubmit }: AddMilestoneFormProps) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [milestoneType, setMilestoneType] = useState<
    | 'deadline'
    | 'hearing'
    | 'meeting'
    | 'document'
    | 'communication'
    | 'status_change'
    | 'other'
  >('other');
  const [dueDate, setDueDate] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) {
      toast.error('请输入里程碑标题');
      return;
    }
    onSubmit(title, description || undefined, milestoneType);
    setTitle('');
    setDescription('');
    setMilestoneType('other');
    setDueDate('');
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          标题 <span className="text-red-500">*</span>
        </label>
        <input
          type="text"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
          placeholder="例如：提交起诉状"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          类型
        </label>
        <select
          value={milestoneType}
          onChange={e => setMilestoneType(e.target.value as any)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          <option value="deadline">截止日期</option>
          <option value="hearing">开庭</option>
          <option value="meeting">会议</option>
          <option value="document">文档</option>
          <option value="communication">沟通</option>
          <option value="status_change">状态变更</option>
          <option value="other">其他</option>
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          截止日期
        </label>
        <input
          type="datetime-local"
          value={dueDate}
          onChange={e => setDueDate(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          描述
        </label>
        <textarea
          value={description}
          onChange={e => setDescription(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 min-h-[80px]"
          placeholder="可选，添加更多细节..."
        />
      </div>

      <button
        type="submit"
        className="w-full px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors font-medium"
      >
        添加里程碑
      </button>
    </form>
  );
}

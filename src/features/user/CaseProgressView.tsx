import { useEffect, useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { FileText, Bell, Clock, CheckCircle, AlertCircle } from 'lucide-react';
import {
  CaseProgressCard,
  CaseTimeline,
  NotificationCenter,
} from '../../components/case-progress';
import {
  useCaseProgress,
  CaseProgressData,
  Milestone,
  Notification,
} from '../../hooks/useCaseProgress';
import { CaseData } from '../../types/case';

interface CaseProgressViewProps {
  cases: CaseData[];
  onLoadCase: (caseData: CaseData) => void;
}

interface CaseProgressWithRelations extends CaseProgressData {
  case: CaseData;
}

export function CaseProgressView({ cases, onLoadCase }: CaseProgressViewProps) {
  const { session } = useAuth();
  const { getCaseProgress, getNotifications, markNotificationsAsRead } =
    useCaseProgress(session?.access_token ?? null);
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null);
  const [progressData, setProgressData] =
    useState<CaseProgressWithRelations | null>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);

  // Load case progress when selected case changes
  useEffect(() => {
    if (selectedCaseId) {
      loadCaseProgress(selectedCaseId);
    }
  }, [selectedCaseId]);

  // Load all notifications on mount
  useEffect(() => {
    loadNotifications();
  }, []);

  const loadCaseProgress = async (caseId: string) => {
    const progress = await getCaseProgress(caseId);
    const caseData = cases.find(c => c.id === caseId);

    if (progress && caseData) {
      setProgressData({ ...progress, case: caseData });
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

  const handleNavigateToCase = (caseId: string) => {
    const caseData = cases.find(c => c.id === caseId);
    if (caseData) {
      onLoadCase(caseData);
    }
  };

  const handleContactLawyer = () => {
    // Navigate to lawyer recommendation
    // This would need a callback to parent component
    console.log('Contact lawyer for case:', selectedCaseId);
  };

  // Get cases with progress tracking
  const casesWithProgress = cases
    .filter(c => c.status !== 'draft')
    .map(caseItem => {
      const hasRelations =
        caseItem.status === 'completed' || caseItem.winRate !== undefined;
      return {
        ...caseItem,
        hasProgress: hasRelations,
      };
    });

  return (
    <div className="space-y-6">
      {/* Header with Notifications */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-gray-900">案件进度追踪</h2>
          <p className="text-sm text-gray-500 mt-1">
            查看案件处理进度、律师联系状态和重要时间节点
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
          onNavigateToCase={handleNavigateToCase}
          onClose={() => setShowNotifications(false)}
        />
      )}

      {/* Case Selection */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h3 className="font-semibold text-gray-900 flex items-center gap-2">
            <FileText className="w-5 h-5" />
            选择案件
          </h3>
        </div>
        <div className="divide-y divide-gray-200">
          {casesWithProgress.length === 0 ? (
            <div className="p-8 text-center">
              <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500">暂无可追踪的案件</p>
              <p className="text-sm text-gray-400 mt-1">
                完成 AI 分析后，案件将出现在这里
              </p>
            </div>
          ) : (
            casesWithProgress.map(caseItem => (
              <div
                key={caseItem.id}
                onClick={() => setSelectedCaseId(caseItem.id!)}
                className={`p-4 cursor-pointer transition-colors ${
                  selectedCaseId === caseItem.id
                    ? 'bg-blue-50 border-l-4 border-blue-600'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <h4 className="font-medium text-gray-900">
                      {caseItem.analysis?.title ||
                        caseItem.conversation?.[0]?.content?.slice(0, 50) +
                          '...' ||
                        '未命名案件'}
                    </h4>
                    <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
                      <span>
                        创建于{' '}
                        {new Date(caseItem.createdAt!).toLocaleDateString(
                          'zh-CN',
                        )}
                      </span>
                      {caseItem.winRate !== undefined && (
                        <span className="text-green-600 flex items-center gap-1">
                          <CheckCircle className="w-3.5 h-3.5" />
                          胜算 {caseItem.winRate}%
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {caseItem.status === 'completed' && (
                      <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">
                        已完成
                      </span>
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
          <CaseProgressCard
            progressStatus={progressData.progress_status}
            onContactLawyer={handleContactLawyer}
            onViewNotifications={() => setShowNotifications(true)}
          />

          {/* Two Column Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Timeline */}
            <CaseTimeline
              milestones={progressData.milestones as unknown as Milestone[]}
              onComplete={async milestoneId => {
                // TODO: Implement milestone completion
                console.log('Complete milestone:', milestoneId);
              }}
            />

            {/* Relations List */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="font-semibold text-gray-900 mb-4">联系的律师</h3>
              {progressData.relations.length === 0 ? (
                <div className="text-center py-8">
                  <FileText className="w-10 h-10 text-gray-300 mx-auto mb-2" />
                  <p className="text-gray-500">暂无联系记录</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {progressData.relations.map(relation => (
                    <div
                      key={relation.id}
                      className="p-4 bg-gray-50 rounded-lg border border-gray-100"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-900">
                          {relation.lawyer_name} 律师
                        </span>
                        <span
                          className={`text-xs px-2 py-1 rounded ${
                            relation.status === 'accepted'
                              ? 'bg-green-100 text-green-700'
                              : relation.status === 'rejected'
                                ? 'bg-red-100 text-red-700'
                                : relation.status === 'pending'
                                  ? 'bg-amber-100 text-amber-700'
                                  : 'bg-gray-100 text-gray-700'
                          }`}
                        >
                          {relation.status === 'accepted' && '已受理'}
                          {relation.status === 'rejected' && '已拒绝'}
                          {relation.status === 'pending' && '待响应'}
                          {relation.status === 'cancelled' && '已取消'}
                          {relation.status === 'completed' && '已完成'}
                          {relation.status === 'in_progress' && '进行中'}
                        </span>
                      </div>
                      <div className="text-sm text-gray-500">
                        <div className="flex items-center gap-1">
                          <Clock className="w-3.5 h-3.5" />
                          联系时间：
                          {new Date(relation.requested_at).toLocaleString(
                            'zh-CN',
                          )}
                        </div>
                        {relation.responded_at && (
                          <div className="flex items-center gap-1 mt-1">
                            <CheckCircle className="w-3.5 h-3.5" />
                            响应时间：
                            {new Date(relation.responded_at).toLocaleString(
                              'zh-CN',
                            )}
                          </div>
                        )}
                        {relation.rejection_reason && (
                          <div className="mt-2 text-red-600 text-xs">
                            拒绝原因：{relation.rejection_reason}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}

      {!selectedCaseId && casesWithProgress.length > 0 && (
        <div className="text-center py-12 bg-white rounded-xl border border-gray-200">
          <AlertCircle className="w-12 h-12 text-blue-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            选择一个案件开始追踪
          </h3>
          <p className="text-gray-500">
            从上方列表中选择一个案件，查看详细的进度信息
          </p>
        </div>
      )}
    </div>
  );
}

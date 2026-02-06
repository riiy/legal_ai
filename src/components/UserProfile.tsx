import { useAuth } from '../contexts/AuthContext';
import { useState } from 'react';
import {
  User,
  Mail,
  Calendar,
  FileText,
  Clock,
  CheckCircle,
  Trash2,
  Eye,
  Plus,
  Coins,
  MessageSquare,
  X,
  MoreVertical,
  Check,
} from 'lucide-react';
import { PointsDisplay } from './PointsDisplay';
import { DailyCheckin } from './DailyCheckin';
import { InvitePage } from './InvitePage';
import { Skeleton } from './ui/skeleton';
import { CaseComments } from './CaseComments';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';

import { CaseData } from '../hooks/useCases';

interface UserProfileProps {
  onLoadCase: (caseData: any) => void;
  onNewCase: () => void;
  onDeleteCase: (caseId: string) => void;
  onUpdateStatus: (caseId: string, status: 'draft' | 'completed') => void;
  cases: CaseData[];
  isLoading?: boolean;
}

export function UserProfile({ onLoadCase, onNewCase, onDeleteCase, onUpdateStatus, cases, isLoading }: UserProfileProps) {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<'cases' | 'points'>('cases');
  const [filter, setFilter] = useState<'all' | 'draft' | 'completed'>('all');
  const [selectedCaseForComments, setSelectedCaseForComments] = useState<CaseData | null>(null);

  const getCaseTitle = (caseItem: CaseData) => {
    const firstUserMessage = caseItem.conversation.find(
      (m: any) => m.role === 'user'
    );
    if (firstUserMessage) {
      return firstUserMessage.content.slice(0, 50) + '...';
    }
    return '未命名案件';
  };

  const getCaseType = (caseItem: CaseData) => {
    // Priority 1: AI Analysis Legal Field
    if (caseItem.analysis?.legalField) {
      return caseItem.analysis.legalField;
    }

    // Priority 2: Keyword based fallback (Legacy)
    const conversationText = caseItem.conversation
      .map((m) => m.content)
      .join(' ')
      .toLowerCase();

    if (conversationText.includes('健身房') || conversationText.includes('摔伤')) {
      return '人身损害';
    } else if (
      conversationText.includes('房东') ||
      conversationText.includes('押金')
    ) {
      return '租赁纠纷';
    } else if (conversationText.includes('工伤')) {
      return '劳动工伤';
    }

    return caseItem.status === 'completed' ? '民事纠纷' : '待分析';
  };

  const filteredCases = cases.filter((c) => {
    if (filter === 'all') return true;
    return c.status === filter;
  });

  return (
    <div className="space-y-6">
      {/* User Info Card */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-xl shadow-lg p-8 text-white">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div className="w-20 h-20 bg-white/20 rounded-full flex items-center justify-center text-3xl font-semibold backdrop-blur">
              {user?.name.charAt(0)}
            </div>
            <div>
              <h2 className="font-semibold text-2xl mb-2">{user?.name}</h2>
              <div className="flex items-center gap-4 text-blue-100">
                <div className="flex items-center gap-2">
                  <Mail className="w-4 h-4" />
                  <span className="text-sm">{user?.email}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Calendar className="w-4 h-4" />
                  <span className="text-sm">
                    加入于 {user?.createdAt && new Date(user.createdAt).toLocaleDateString('zh-CN')}
                  </span>
                </div>
              </div>
            </div>
          </div>
          <button
            onClick={onNewCase}
            className="bg-white text-blue-600 px-4 py-2 rounded-lg hover:bg-blue-50 transition-colors flex items-center gap-2 font-medium"
          >
            <Plus className="w-4 h-4" />
            新建咨询
          </button>
        </div>

        {/* Navigation Tabs */}
        <div className="flex gap-6 mt-8 border-b border-blue-500/30">
          <button
            onClick={() => setActiveTab('cases')}
            className={`pb-3 font-medium transition-colors relative ${activeTab === 'cases' ? 'text-white' : 'text-blue-200 hover:text-white'
              }`}
          >
            我的案件
            {activeTab === 'cases' && (
              <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-white rounded-t-full" />
            )}
          </button>
          <button
            onClick={() => setActiveTab('points')}
            className={`pb-3 font-medium transition-colors relative flex items-center gap-2 ${activeTab === 'points' ? 'text-white' : 'text-blue-200 hover:text-white'
              }`}
          >
            <Coins className="w-4 h-4" />
            积分中心
            {activeTab === 'points' && (
              <div className="absolute bottom-0 left-0 right-0 h-0.5 bg-white rounded-t-full" />
            )}
          </button>
        </div>
      </div>

      {activeTab === 'cases' ? (
        /* Cases List */
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                <FileText className="w-5 h-5" />
                我的案件
              </h3>

              {/* Filter */}
              <div className="flex gap-2">
                <button
                  onClick={() => setFilter('all')}
                  className={`px-4 py-2 text-sm rounded-lg transition-colors ${filter === 'all'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                >
                  全部
                </button>
                <button
                  onClick={() => setFilter('draft')}
                  className={`px-4 py-2 text-sm rounded-lg transition-colors ${filter === 'draft'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                >
                  进行中
                </button>
                <button
                  onClick={() => setFilter('completed')}
                  className={`px-4 py-2 text-sm rounded-lg transition-colors ${filter === 'completed'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                >
                  已完成
                </button>
              </div>
            </div>
          </div>

          <div className="divide-y divide-gray-200">
            {isLoading ? (
              /* Skeleton Loading State */
              Array.from({ length: 3 }).map((_, i) => (
                <div key={i} className="p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex-1 space-y-3">
                      <div className="flex items-center gap-3">
                        <Skeleton className="h-5 w-48" />
                        <Skeleton className="h-5 w-16" />
                        <Skeleton className="h-5 w-20" />
                      </div>
                      <div className="flex items-center gap-4">
                        <Skeleton className="h-4 w-32" />
                        <Skeleton className="h-4 w-32" />
                        <Skeleton className="h-4 w-24" />
                      </div>
                      <div className="flex items-center gap-4">
                        <Skeleton className="h-3 w-20" />
                        <Skeleton className="h-3 w-20" />
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Skeleton className="h-10 w-20 rounded-lg" />
                      <Skeleton className="h-10 w-10 rounded-lg" />
                    </div>
                  </div>
                </div>
              ))
            ) : filteredCases.length === 0 ? (
              <div className="p-12 text-center">
                <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500 mb-4">
                  {filter === 'all'
                    ? '还没有任何案件记录'
                    : filter === 'draft'
                      ? '没有进行中的案件'
                      : '没有已完成的案件'}
                </p>
                <button
                  onClick={onNewCase}
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  开始新咨询
                </button>
              </div>
            ) : (
              filteredCases.map((caseItem) => (
                <div
                  key={caseItem.id}
                  className="p-6 hover:bg-gray-50 transition-colors"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-2">
                        <h4 className="font-medium text-gray-900">
                          {getCaseTitle(caseItem)}
                        </h4>
                        <span
                          className={`text-xs px-2 py-1 rounded ${caseItem.status === 'completed'
                            ? 'bg-green-100 text-green-700'
                            : 'bg-yellow-100 text-yellow-700'
                            }`}
                        >
                          {caseItem.status === 'completed' ? '已完成' : '进行中'}
                        </span>
                        <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                          {getCaseType(caseItem)}
                        </span>
                      </div>

                      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-gray-500">
                        <div className="flex items-center gap-1">
                          <Calendar className="w-4 h-4" />
                          创建于{' '}
                          {caseItem.createdAt && new Date(caseItem.createdAt).toLocaleDateString(
                            'zh-CN'
                          )}
                        </div>
                        <div className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          更新于{' '}
                          {caseItem.updatedAt && new Date(caseItem.updatedAt).toLocaleDateString(
                            'zh-CN'
                          )}
                        </div>
                        {(caseItem.winRate !== undefined && caseItem.winRate !== null) || caseItem.analysis ? (
                          <div className="flex items-center gap-1 text-green-600">
                            <CheckCircle className="w-4 h-4" />
                            胜算 {caseItem.winRate ?? caseItem.analysis?.winRate}%
                          </div>
                        ) : (
                          <div className="flex items-center gap-1 text-gray-400">
                            <Clock className="w-4 h-4" />
                            分析中...
                          </div>
                        )}
                      </div>

                      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 mt-3 text-xs text-gray-500">
                        <span>对话 {caseItem.conversation.length} 条</span>
                        <span>证据 {caseItem.evidence.length} 项</span>
                        <div className="flex items-center gap-1 text-amber-600 font-medium">
                          <Coins className="w-3 h-3" />
                          消耗 {caseItem.totalPointsCost || 0} 积分
                        </div>
                      </div>

                      {caseItem.analysis?.summary && (
                        <div className="mt-3 p-3 bg-gray-50 rounded-lg border border-gray-100">
                          <p className="text-xs text-gray-600 leading-relaxed line-clamp-2">
                            {caseItem.analysis.summary}
                          </p>
                        </div>
                      )}
                    </div>

                    <div className="flex items-center gap-2">
                      {caseItem.hasComments && (
                        <button
                          onClick={() => setSelectedCaseForComments(caseItem)}
                          className="px-3 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors flex items-center gap-2 text-sm"
                          title="查看律师评论"
                        >
                          <MessageSquare className="w-4 h-4" />
                          评论
                        </button>
                      )}
                      <button
                        onClick={() => onLoadCase(caseItem)}
                        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2 text-sm"
                      >
                        <Eye className="w-4 h-4" />
                        查看
                      </button>

                      <DropdownMenu>
                        <DropdownMenuTrigger className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-50 rounded-lg transition-colors focus:outline-none">
                          <MoreVertical className="w-4 h-4" />
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          {caseItem.status !== 'completed' && (
                            <DropdownMenuItem
                              onClick={() => caseItem.id && onUpdateStatus(caseItem.id, 'completed')}
                              className="text-green-600 focus:text-green-700 focus:bg-green-50"
                            >
                              <Check className="w-4 h-4 mr-2" />
                              标记完成
                            </DropdownMenuItem>
                          )}
                          <DropdownMenuItem
                            onClick={() => caseItem.id && onDeleteCase(caseItem.id)}
                            className="text-red-600 focus:text-red-700 focus:bg-red-50"
                          >
                            <Trash2 className="w-4 h-4 mr-2" />
                            删除案件
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      ) : (
        /* Points Tab */
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <PointsDisplay />
            <DailyCheckin />
          </div>
          <InvitePage />
        </div>
      )
      }

      {/* Privacy Notice */}
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
        <div className="flex items-start gap-3">
          <User className="w-6 h-6 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-medium text-blue-900 mb-2">安全保障</h3>
            <p className="text-sm text-blue-800 leading-relaxed">
              您的所有案件信息都经过加密处理并安全存储在我们的服务器中。我们严格遵守隐私保护协议，不会将您的个人数据分享给任何第三方。您可以随时管理或删除您的案件记录。
            </p>
          </div>
        </div>
      </div>

      {/* Case Comments Modal */}
      {
        selectedCaseForComments && (
          <div
            className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-6"
            onClick={() => setSelectedCaseForComments(null)}
          >
            <div
              className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-6 border-b border-gray-200 flex items-center justify-between">
                <h3 className="text-xl font-semibold text-gray-900 flex items-center gap-2">
                  <MessageSquare className="w-5 h-5" />
                  律师评论
                </h3>
                <button
                  onClick={() => setSelectedCaseForComments(null)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <X className="w-6 h-6" />
                </button>
              </div>
              <div className="p-6">
                {/* Case Summary */}
                <div className="mb-6 p-4 bg-gray-50 rounded-lg">
                  <h4 className="font-medium text-gray-900 mb-2">案件摘要</h4>
                  <p className="text-sm text-gray-600">
                    {selectedCaseForComments.conversation.find((m: any) => m.role === 'user')?.content.slice(0, 200) || '无描述'}...
                  </p>
                </div>

                {/* Comments Section */}
                {selectedCaseForComments.id && <CaseComments caseId={selectedCaseForComments.id} role="user" />}
              </div>
            </div>
          </div>
        )
      }
    </div >
  );
}
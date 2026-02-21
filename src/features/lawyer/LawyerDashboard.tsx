import { useLawyerAuth } from '../../contexts/LawyerAuthContext';
import { useState, useEffect, useCallback } from 'react';
import {
  Briefcase,
  Mail,
  Phone,
  Building2,
  CreditCard,
  MapPin,
  Star,
  Award,
  FileText,
  TrendingUp,
  Users,
  User,
  Shield,
  CheckCircle,
  AlertCircle,
  LogOut,
  Coins,
  Edit2,
  Save,
  X,
  Calendar,
  Eye,
  MessageSquare,
  Clock,
  MessageCircle,
} from 'lucide-react';
import { PointsDisplay } from '../../components/shared/PointsDisplay';
import { LawyerRecharge } from './LawyerRecharge';
import { InvitePage } from '../auth/InvitePage';
import { DailyCheckin } from '../user/DailyCheckin';
import { CaseTagSelect } from '../user/CaseTagSelect';
import { useLawyerCases } from '../../hooks/useLawyerCases';
import { Skeleton } from '../../components/ui/skeleton';
import { toast } from 'sonner';
import { CaseComments } from '../user/CaseComments';
import { LawyerClassicCases } from './LawyerClassicCases';
import { MarkdownRenderer } from '../../components/shared/MarkdownRenderer';
import { SimilarCases } from '../user/SimilarCases';
import { ConversationList } from '../../components/shared/ConversationList';
import { ChatThread } from '../../components/shared/ChatThread';
import { useConversations, useChat } from '../../hooks/useMessages';
import type { ConversationData } from '../../types/messaging';

export function LawyerDashboard() {
  const { lawyer, logout, updateProfile, session } = useLawyerAuth();
  const {
    cases,
    leads,
    isLoading: casesLoading,
    unlockDetail,
    getCaseDetail,
    unlockLead,
    unlockContact,
    fetchCases,
  } = useLawyerCases();
  const [activeTab, setActiveTab] = useState<
    'overview' | 'points' | 'profile' | 'classic-cases' | 'messages'
  >('overview');
  const [isEditing, setIsEditing] = useState(false);
  const [selectedCaseId, setSelectedCaseId] = useState<string | null>(null);
  const [caseDetail, setCaseDetail] = useState<any | null>(null);
  const [selectedConversation, setSelectedConversation] =
    useState<ConversationData | null>(null);

  // Messaging hooks
  const {
    conversations,
    totalUnread,
    isLoading: convLoading,
    createConversation,
  } = useConversations(
    'lawyer',
    lawyer ? ((session as any)?.access_token ?? null) : null,
  );

  const {
    messages: chatMessages,
    isLoading: chatLoading,
    sendMessage,
    uploadFile,
    markAsRead,
  } = useChat(
    selectedConversation?.id ?? null,
    'lawyer',
    lawyer ? ((session as any)?.access_token ?? null) : null,
  );

  const handleMarkAsRead = useCallback(() => {
    markAsRead();
  }, [markAsRead]);

  const [editForm, setEditForm] = useState({
    name: '',
    phone: '',
    lawFirm: '',
    licenseNumber: '',
    location: '',
    introduction: '',
    specialties: [] as string[],
  });

  const handleUnlockCase = async (caseId: string) => {
    try {
      const result = await unlockDetail(caseId);
      toast.success(result.message);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : '解锁失败');
    }
  };

  const handleUnlockLead = async (leadId: string) => {
    try {
      const result = await unlockLead(leadId);
      toast.success(result.message);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : '解锁失败');
    }
  };

  const handleViewDetail = async (caseId: string) => {
    setSelectedCaseId(caseId);
    try {
      const detail = await getCaseDetail(caseId);
      setCaseDetail(detail);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : '获取详情失败');
      setSelectedCaseId(null);
    }
  };

  const handleStartChat = async () => {
    if (!selectedCaseId) return;
    try {
      const conv = await createConversation(selectedCaseId);
      if (conv) {
        setSelectedCaseId(null);
        setCaseDetail(null);
        setSelectedConversation(conv);
        setActiveTab('messages');
        toast.success('对话已创建');
      }
    } catch (err) {
      toast.error(err instanceof Error ? err.message : '创建对话失败');
    }
  };

  useEffect(() => {
    if (lawyer) {
      setEditForm({
        name: lawyer.name,
        phone: lawyer.phone,
        lawFirm: lawyer.lawFirm,
        licenseNumber: lawyer.licenseNumber,
        location: lawyer.location || '',
        specialties: lawyer.specialties || [],
        introduction: lawyer.introduction || '',
      });
    }
  }, [lawyer]);

  const handleSaveProfile = async () => {
    try {
      await updateProfile(editForm);
      setIsEditing(false);
      alert('个人资料更新成功');
    } catch (err) {
      alert(err instanceof Error ? err.message : '更新失败');
    }
  };

  const handleCancelEdit = () => {
    if (lawyer) {
      setEditForm({
        name: lawyer.name,
        phone: lawyer.phone,
        lawFirm: lawyer.lawFirm,
        licenseNumber: lawyer.licenseNumber,
        location: lawyer.location || '',
        specialties: lawyer.specialties || [],
        introduction: lawyer.introduction || '',
      });
    }
    setIsEditing(false);
  };

  if (!lawyer) return null;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 md:px-6 py-4">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-indigo-600 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Briefcase className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h1 className="font-semibold text-gray-900">律师工作台</h1>
                  <p className="text-sm text-gray-500">专业法律服务管理</p>
                </div>
              </div>

              {/* Mobile Logout Button (Visible only on mobile) */}
              <button
                onClick={logout}
                className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors md:hidden"
                title="退出登录"
              >
                <LogOut className="w-5 h-5" />
              </button>
            </div>

            <div className="flex items-center justify-between md:gap-3">
              <PointsDisplay />
              <div className="flex items-center gap-3">
                <div className="text-right hidden md:block">
                  <p className="text-sm font-medium text-gray-900">
                    {lawyer.name}
                  </p>
                  <p className="text-xs text-gray-500">{lawyer.lawFirm}</p>
                </div>
                <button
                  onClick={logout}
                  className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors hidden md:block"
                  title="退出登录"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="bg-white border-b border-gray-200 sticky top-0 z-40 shadow-sm md:shadow-none md:static">
        <div className="max-w-7xl mx-auto px-4 md:px-6">
          <div className="flex gap-6 md:gap-8 overflow-x-auto no-scrollbar -mx-4 px-4 md:mx-0 md:px-0">
            <button
              onClick={() => setActiveTab('overview')}
              className={`py-3 md:py-4 border-b-2 font-medium transition-colors whitespace-nowrap ${
                activeTab === 'overview'
                  ? 'border-indigo-600 text-indigo-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              工作概览
            </button>
            <button
              onClick={() => setActiveTab('points')}
              className={`py-3 md:py-4 border-b-2 font-medium transition-colors flex items-center gap-2 whitespace-nowrap ${
                activeTab === 'points'
                  ? 'border-indigo-600 text-indigo-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <Coins className="w-4 h-4" />
              积分管理
            </button>
            <button
              onClick={() => setActiveTab('profile')}
              className={`py-3 md:py-4 border-b-2 font-medium transition-colors whitespace-nowrap ${
                activeTab === 'profile'
                  ? 'border-indigo-600 text-indigo-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              个人资料
            </button>
            <button
              onClick={() => setActiveTab('classic-cases')}
              className={`py-3 md:py-4 border-b-2 font-medium transition-colors flex items-center gap-2 whitespace-nowrap ${
                activeTab === 'classic-cases'
                  ? 'border-indigo-600 text-indigo-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <Award className="w-4 h-4" />
              经典案例
            </button>
            <button
              onClick={() => setActiveTab('messages')}
              className={`py-3 md:py-4 border-b-2 font-medium transition-colors flex items-center gap-2 whitespace-nowrap ${
                activeTab === 'messages'
                  ? 'border-indigo-600 text-indigo-600'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              <MessageCircle className="w-4 h-4" />
              消息
              {totalUnread > 0 && (
                <span className="min-w-[18px] h-[18px] bg-red-500 text-white text-[10px] font-semibold rounded-full flex items-center justify-center px-1">
                  {totalUnread > 99 ? '99+' : totalUnread}
                </span>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 md:px-6 py-6 md:py-8">
        {activeTab === 'overview' && (
          <div className="space-y-6">
            {/* Verification Status */}
            {!lawyer.verified && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-6">
                <div className="flex items-start gap-3">
                  <AlertCircle className="w-6 h-6 text-yellow-600 flex-shrink-0 mt-0.5" />
                  <div className="flex-1">
                    <h3 className="font-medium text-yellow-900 mb-2">
                      账号审核中
                    </h3>
                    <p className="text-sm text-yellow-800 leading-relaxed">
                      您的律师账号正在审核中，审核通过后您将能够接收用户咨询。我们会在1-2个工作日内完成审核，请耐心等待。
                    </p>
                  </div>
                </div>
              </div>
            )}

            {lawyer.verified && (
              <div className="bg-green-50 border border-green-200 rounded-xl p-6">
                <div className="flex items-start gap-3">
                  <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0 mt-0.5" />
                  <div className="flex-1">
                    <h3 className="font-medium text-green-900 mb-2">
                      账号已认证
                    </h3>
                    <p className="text-sm text-green-800 leading-relaxed">
                      您的律师账号已通过审核，可以正常接收用户咨询并提供法律服务。
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                    <FileText className="w-6 h-6 text-blue-600" />
                  </div>
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-1">
                  {lawyer.caseCount || 0}
                </div>
                <div className="text-sm text-gray-600">处理案件数</div>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 bg-yellow-100 rounded-lg flex items-center justify-center">
                    <Star className="w-6 h-6 text-yellow-600" />
                  </div>
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-1">
                  {lawyer.rating ? lawyer.rating.toFixed(1) : '0.0'}
                </div>
                <div className="text-sm text-gray-600">平均评分</div>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center">
                    <Users className="w-6 h-6 text-purple-600" />
                  </div>
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-1">
                  {lawyer.reviewCount || 0}
                </div>
                <div className="text-sm text-gray-600">用户评价</div>
              </div>

              <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
                    <TrendingUp className="w-6 h-6 text-green-600" />
                  </div>
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-1">
                  {lawyer.verified ? '已认证' : '审核中'}
                </div>
                <div className="text-sm text-gray-600">账号状态</div>
              </div>
            </div>

            {/* Direct Leads Section */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
              <div className="p-4 md:p-6 border-b border-gray-200 flex items-center justify-between bg-indigo-50/50">
                <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-indigo-600" />
                  定向案源 <span className="hidden md:inline">(直通车)</span>
                </h3>
                <span className="text-xs font-medium text-indigo-600 bg-indigo-100 px-2 py-1 rounded">
                  客户主动联系 · 免费解锁
                </span>
              </div>

              <div className="divide-y divide-gray-200">
                {casesLoading ? (
                  <div className="p-6">
                    <Skeleton className="h-20 w-full" />
                  </div>
                ) : leads.length === 0 ? (
                  <div className="p-12 text-center">
                    <MessageSquare className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <p className="text-gray-500">暂无定向案源</p>
                  </div>
                ) : (
                  leads.map(lead => {
                    const caseData = lead.case;
                    const title =
                      caseData?.analysis?.title ||
                      caseData?.analysis?.summary ||
                      caseData?.conversation?.[0]?.content ||
                      '无描述案件';
                    const displayTitle =
                      title.length > 50
                        ? title.substring(0, 50) + '...'
                        : title;

                    return (
                      <div
                        key={lead.id}
                        className="p-4 md:p-6 hover:bg-gray-50 transition-colors"
                      >
                        <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                          <div className="flex-1">
                            <div className="flex flex-wrap items-center gap-2 md:gap-3 mb-2">
                              <h4 className="font-medium text-gray-900 line-clamp-2">
                                {displayTitle}
                              </h4>
                              <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded whitespace-nowrap">
                                限时免费
                              </span>
                            </div>
                            <div className="flex flex-wrap items-center gap-2 md:gap-4 text-xs md:text-sm text-gray-500">
                              <div className="flex items-center gap-1">
                                <Clock className="w-3 h-3 md:w-4 md:h-4" />
                                申请于{' '}
                                {new Date(lead.created_at).toLocaleString(
                                  'zh-CN',
                                )}
                              </div>
                              <div
                                className={`px-2 py-0.5 rounded ${
                                  lead.status === 'new'
                                    ? 'bg-blue-100 text-blue-700'
                                    : 'bg-gray-100 text-gray-700'
                                }`}
                              >
                                {lead.status === 'new'
                                  ? '新申请'
                                  : lead.status === 'viewed'
                                    ? '已查看'
                                    : '已解锁'}
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-2 w-full md:w-auto">
                            {lead.status !== 'unlocked' ? (
                              <button
                                onClick={() => handleUnlockLead(lead.id)}
                                className="flex-1 md:flex-none justify-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm flex items-center gap-2"
                              >
                                <Shield className="w-4 h-4" />
                                免费解锁
                              </button>
                            ) : (
                              <button
                                onClick={() => handleViewDetail(lead.case_id)}
                                className="flex-1 md:flex-none justify-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm flex items-center gap-2"
                              >
                                <Eye className="w-4 h-4" />
                                查看详情
                              </button>
                            )}
                          </div>
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </div>

            {/* Case Leads Section */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
              <div className="p-4 md:p-6 border-b border-gray-200 flex items-center justify-between">
                <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                  <Briefcase className="w-5 h-5 text-indigo-600" />
                  最新案源
                </h3>
                <span className="text-xs text-gray-500">
                  仅展示已完成 AI 分析的案件
                </span>
              </div>

              <div className="divide-y divide-gray-200">
                {casesLoading ? (
                  Array.from({ length: 3 }).map((_, i) => (
                    <div key={i} className="p-6 space-y-4">
                      <div className="flex justify-between">
                        <Skeleton className="h-6 w-1/3" />
                        <Skeleton className="h-6 w-24" />
                      </div>
                      <Skeleton className="h-4 w-full" />
                      <div className="flex gap-4">
                        <Skeleton className="h-4 w-32" />
                        <Skeleton className="h-4 w-32" />
                      </div>
                    </div>
                  ))
                ) : cases.length === 0 ? (
                  <div className="p-12 text-center">
                    <Briefcase className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <p className="text-gray-500">暂无符合条件的案源</p>
                  </div>
                ) : (
                  cases.map(c => (
                    <div
                      key={c.id}
                      className="p-4 md:p-6 hover:bg-gray-50 transition-colors"
                    >
                      <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-3">
                        <div className="flex-1">
                          <div className="flex flex-wrap items-center gap-2 md:gap-3 mb-2">
                            <h4 className="font-medium text-gray-900 line-clamp-2">
                              {c.title || c.summary || '无描述案件'}
                            </h4>
                            <span className="text-xs bg-indigo-100 text-indigo-700 px-2 py-1 rounded whitespace-nowrap">
                              价值 {c.total_points_cost} 积分
                            </span>
                          </div>
                          <div className="flex flex-wrap items-center gap-2 md:gap-4 text-xs md:text-sm text-gray-500">
                            <div className="flex items-center gap-1">
                              <Calendar className="w-3 h-3 md:w-4 md:h-4" />
                              发布于{' '}
                              {new Date(c.created_at).toLocaleDateString(
                                'zh-CN',
                              )}
                            </div>
                            {c.win_rate !== null ? (
                              <div className="flex items-center gap-1 text-green-600">
                                <CheckCircle className="w-3 h-3 md:w-4 md:h-4" />
                                胜率预测 {c.win_rate}%
                              </div>
                            ) : (
                              <div className="flex items-center gap-1 text-gray-400">
                                <Clock className="w-3 h-3 md:w-4 md:h-4" />
                                胜率计算中
                              </div>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center gap-2 w-full md:w-auto">
                          {!c.detail_unlocked ? (
                            <button
                              onClick={() => handleUnlockCase(c.id)}
                              className="flex-1 md:flex-none justify-center px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm flex items-center gap-2"
                            >
                              <Shield className="w-4 h-4" />
                              解锁详情 ({Math.floor(
                                c.total_points_cost / 2,
                              )}{' '}
                              积分)
                            </button>
                          ) : (
                            <>
                              <button
                                onClick={() => handleViewDetail(c.id)}
                                className="flex-1 md:flex-none justify-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors text-sm flex items-center gap-2"
                              >
                                <Eye className="w-4 h-4" />
                                查看详情
                              </button>
                              {c.contact_unlocked ? (
                                <button
                                  onClick={async () => {
                                    try {
                                      const conv = await createConversation(
                                        c.id,
                                      );
                                      if (conv) {
                                        setSelectedConversation(conv);
                                        setActiveTab('messages');
                                        toast.success('对话已创建');
                                      }
                                    } catch (err) {
                                      toast.error(
                                        err instanceof Error
                                          ? err.message
                                          : '创建对话失败',
                                      );
                                    }
                                  }}
                                  className="flex-1 md:flex-none justify-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm flex items-center gap-2"
                                >
                                  <MessageCircle className="w-4 h-4" />
                                  发起对话
                                </button>
                              ) : (
                                <button
                                  onClick={async () => {
                                    try {
                                      const result = await unlockContact(c.id);
                                      toast.success(result.message);
                                    } catch (err) {
                                      toast.error(
                                        err instanceof Error
                                          ? err.message
                                          : '解锁失败',
                                      );
                                    }
                                  }}
                                  className="flex-1 md:flex-none justify-center px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700 transition-colors text-sm flex items-center gap-2"
                                >
                                  <Phone className="w-4 h-4" />
                                  解锁联系方式
                                </button>
                              )}
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'points' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <LawyerRecharge />
              <div className="space-y-6">
                <DailyCheckin />
                <div className="bg-white rounded-lg shadow p-6">
                  <h3 className="font-semibold text-gray-900 mb-2">
                    积分规则说明
                  </h3>
                  <ul className="list-disc list-inside text-sm text-gray-600 space-y-2">
                    <li>查看案件详情：扣除案件积分的50%</li>
                    <li>获取用户联系方式：扣除定额积分 (例如 500 积分)</li>
                    <li>充值比例：1元 = 100积分</li>
                    <li>每日打卡：获得10积分</li>
                    <li>邀请律师好友：每成功邀请一位获得200积分</li>
                  </ul>
                </div>
              </div>
            </div>
            <InvitePage />
          </div>
        )}

        {activeTab === 'profile' && (
          <div className="space-y-6">
            {/* Profile Card */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
              <div className="bg-gradient-to-r from-indigo-600 to-indigo-700 p-8 text-white">
                <div className="flex items-center gap-4">
                  <div className="w-20 h-20 bg-white/20 rounded-full flex items-center justify-center text-3xl font-semibold backdrop-blur">
                    {lawyer.name ? lawyer.name.charAt(0) : '?'}
                  </div>
                  <div>
                    <h2 className="font-semibold text-2xl mb-1">
                      {lawyer.name}
                    </h2>
                    <div className="flex items-center gap-2">
                      {lawyer.verified ? (
                        <span className="inline-flex items-center gap-1 bg-white/20 px-2 py-1 rounded text-sm">
                          <Shield className="w-4 h-4" />
                          已认证律师
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 bg-white/20 px-2 py-1 rounded text-sm">
                          <AlertCircle className="w-4 h-4" />
                          待审核
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              <div className="p-8 space-y-6">
                {/* Basic Info */}
                {/* Basic Info */}
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="font-medium text-gray-900 flex items-center gap-2">
                      <Award className="w-5 h-5" />
                      基本信息
                    </h3>
                    {!isEditing ? (
                      <button
                        onClick={() => setIsEditing(true)}
                        className="flex items-center gap-1 text-sm text-indigo-600 hover:text-indigo-700 font-medium"
                      >
                        <Edit2 className="w-4 h-4" />
                        编辑资料
                      </button>
                    ) : (
                      <div className="flex items-center gap-2">
                        <button
                          onClick={handleCancelEdit}
                          className="flex items-center gap-1 text-sm text-gray-600 hover:text-gray-700 font-medium px-3 py-1.5 rounded-lg hover:bg-gray-100"
                        >
                          <X className="w-4 h-4" />
                          取消
                        </button>
                        <button
                          onClick={handleSaveProfile}
                          className="flex items-center gap-1 text-sm text-white bg-indigo-600 hover:bg-indigo-700 font-medium px-3 py-1.5 rounded-lg transition-colors"
                        >
                          <Save className="w-4 h-4" />
                          保存
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <Mail className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">邮箱</div>
                        <div className="text-gray-900 py-1.5">
                          {lawyer.email}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <User className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">姓名</div>
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.name}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                name: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
                            placeholder="请输入姓名"
                          />
                        ) : (
                          <div className="text-gray-900 py-1.5">
                            {lawyer.name}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <Phone className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">
                          联系电话
                        </div>
                        {isEditing ? (
                          <input
                            type="tel"
                            value={editForm.phone}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                phone: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
                            placeholder="请输入联系电话"
                          />
                        ) : (
                          <div className="text-gray-900 py-1.5">
                            {lawyer.phone || '未设置'}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <Building2 className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">
                          所在律所
                        </div>
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.lawFirm}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                lawFirm: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
                            placeholder="请输入律所名称"
                          />
                        ) : (
                          <div className="text-gray-900 py-1.5">
                            {lawyer.lawFirm || '未设置'}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <CreditCard className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">
                          律师证号
                        </div>
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.licenseNumber}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                licenseNumber: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
                            placeholder="请输入律师证号"
                          />
                        ) : (
                          <div className="text-gray-900 font-mono py-1.5">
                            {lawyer.licenseNumber || '未设置'}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <MapPin className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">
                          执业地点
                        </div>
                        {isEditing ? (
                          <input
                            type="text"
                            value={editForm.location}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                location: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white"
                            placeholder="请输入执业城市/地区"
                          />
                        ) : (
                          <div className="text-gray-900 py-1.5">
                            {lawyer.location || '未设置'}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Introduction */}
                  <div className="mt-4">
                    <div className="flex items-start gap-3 p-4 bg-gray-50 rounded-lg">
                      <FileText className="w-5 h-5 text-gray-400 mt-2" />
                      <div className="flex-1">
                        <div className="text-sm text-gray-600 mb-1">
                          个人简介
                        </div>
                        {isEditing ? (
                          <textarea
                            value={editForm.introduction}
                            onChange={e =>
                              setEditForm(prev => ({
                                ...prev,
                                introduction: e.target.value,
                              }))
                            }
                            className="w-full mt-1 px-2 py-1.5 border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-indigo-500 bg-white min-h-[100px]"
                            placeholder="请输入个人简介，介绍您的执业经历、擅长领域等..."
                          />
                        ) : (
                          <div className="text-gray-900 py-1.5 whitespace-pre-wrap leading-relaxed">
                            {lawyer.introduction || '暂无简介'}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Specialties */}
                <div>
                  <h3 className="font-medium text-gray-900 mb-4">专业领域</h3>
                  {isEditing ? (
                    <CaseTagSelect
                      value={editForm.specialties}
                      onChange={val =>
                        setEditForm(prev => ({ ...prev, specialties: val }))
                      }
                    />
                  ) : (
                    <div className="flex flex-wrap gap-2">
                      {lawyer.specialties.map(specialty => (
                        <span
                          key={specialty}
                          className="px-4 py-2 bg-indigo-100 text-indigo-700 rounded-lg text-sm font-medium"
                        >
                          {specialty}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                {/* Stats */}
                <div className="border-t border-gray-200 pt-6">
                  <h3 className="font-medium text-gray-900 mb-4">执业数据</h3>
                  <div className="grid grid-cols-3 gap-6">
                    <div className="text-center p-4 bg-gray-50 rounded-lg">
                      <div className="text-2xl font-bold text-gray-900 mb-1">
                        {lawyer.caseCount || 0}
                      </div>
                      <div className="text-sm text-gray-600">处理案件</div>
                    </div>
                    <div className="text-center p-4 bg-gray-50 rounded-lg">
                      <div className="text-2xl font-bold text-gray-900 mb-1">
                        {lawyer.rating ? lawyer.rating.toFixed(1) : '0.0'}
                      </div>
                      <div className="text-sm text-gray-600">平均评分</div>
                    </div>
                    <div className="text-center p-4 bg-gray-50 rounded-lg">
                      <div className="text-2xl font-bold text-gray-900 mb-1">
                        {lawyer.reviewCount || 0}
                      </div>
                      <div className="text-sm text-gray-600">用户评价</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'classic-cases' && <LawyerClassicCases />}

        {activeTab === 'messages' && (
          <div
            className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden"
            style={{ minHeight: '500px' }}
          >
            {selectedConversation ? (
              <div style={{ height: '600px' }}>
                <ChatThread
                  messages={chatMessages}
                  isLoading={chatLoading}
                  currentUserId={lawyer?.id || ''}
                  currentUserType="lawyer"
                  partnerName={selectedConversation.userName}
                  onSend={sendMessage}
                  onUpload={uploadFile}
                  onMarkAsRead={handleMarkAsRead}
                  onBack={() => setSelectedConversation(null)}
                />
              </div>
            ) : (
              <div className="p-6">
                <h3 className="font-semibold text-gray-900 flex items-center gap-2 mb-4">
                  <MessageCircle className="w-5 h-5" />
                  消息中心
                  {totalUnread > 0 && (
                    <span className="text-sm text-gray-500">
                      ({totalUnread} 条未读)
                    </span>
                  )}
                </h3>
                <ConversationList
                  conversations={conversations}
                  isLoading={convLoading}
                  role="lawyer"
                  onSelect={conv => setSelectedConversation(conv)}
                />
              </div>
            )}
          </div>
        )}
      </main>

      {/* Case Detail Modal */}
      {selectedCaseId && caseDetail && (
        <div
          className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-6"
          onClick={() => {
            setSelectedCaseId(null);
            setCaseDetail(null);
          }}
        >
          <div
            className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
            onClick={e => e.stopPropagation()}
          >
            <div className="p-6 border-b border-gray-200 flex items-center justify-between">
              <h3 className="text-xl font-semibold text-gray-900">案件详情</h3>
              <div className="flex items-center gap-2">
                {caseDetail.user_contact ? (
                  <button
                    onClick={handleStartChat}
                    className="flex items-center gap-1.5 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-sm font-medium"
                  >
                    <MessageCircle className="w-4 h-4" />
                    发起对话
                  </button>
                ) : (
                  <button
                    onClick={async () => {
                      if (!selectedCaseId) return;
                      try {
                        const result = await unlockContact(selectedCaseId);
                        toast.success(result.message);
                        // Refresh the case detail to show user_contact
                        const detail = await getCaseDetail(selectedCaseId);
                        setCaseDetail(detail);
                        await fetchCases();
                      } catch (err) {
                        toast.error(
                          err instanceof Error ? err.message : '解锁失败',
                        );
                      }
                    }}
                    className="flex items-center gap-1.5 px-4 py-2 bg-amber-600 text-white rounded-lg hover:bg-amber-700 transition-colors text-sm font-medium"
                  >
                    <Phone className="w-4 h-4" />
                    解锁联系方式
                  </button>
                )}
                <button
                  onClick={() => {
                    setSelectedCaseId(null);
                    setCaseDetail(null);
                  }}
                  className="text-gray-500 hover:text-gray-700"
                >
                  <X className="w-6 h-6" />
                </button>
              </div>
            </div>
            <div className="p-6 space-y-6">
              {/* Win Rate Banner */}
              <div className="bg-indigo-50 border border-indigo-100 rounded-lg p-4 flex items-center justify-between">
                <div>
                  <div className="text-sm text-indigo-800 font-medium">
                    AI 胜算评估
                  </div>
                  <div className="text-xs text-indigo-600 mt-1">
                    基于案情描述与证据分析
                  </div>
                </div>
                <div className="text-2xl font-bold text-indigo-700">
                  {caseDetail.win_rate !== null
                    ? `${caseDetail.win_rate}%`
                    : '分析中'}
                </div>
              </div>

              {/* Analysis */}
              {caseDetail.analysis && (
                <div className="space-y-6">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                      <FileText className="w-5 h-5 text-gray-500" />
                      案情总结
                    </h4>
                    <div className="bg-gray-50 rounded-lg p-4">
                      <MarkdownRenderer
                        content={caseDetail.analysis.summary}
                        className="text-sm text-gray-700 leading-relaxed"
                      />
                    </div>
                  </div>

                  {/* Dispute Focus */}
                  {caseDetail.analysis.dispute_focus &&
                    caseDetail.analysis.dispute_focus.length > 0 && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                          <AlertCircle className="w-5 h-5 text-amber-500" />
                          争议焦点
                        </h4>
                        <div className="space-y-2">
                          {caseDetail.analysis.dispute_focus.map(
                            (focus: string, idx: number) => (
                              <div
                                key={idx}
                                className="bg-amber-50 border-l-2 border-amber-400 p-3 rounded-r"
                              >
                                <p className="text-xs text-amber-900 font-medium">
                                  {idx + 1}. {focus}
                                </p>
                              </div>
                            ),
                          )}
                        </div>
                      </div>
                    )}

                  {/* Logic Chain */}
                  {caseDetail.analysis.logic_chain &&
                    caseDetail.analysis.logic_chain.length > 0 && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                          <TrendingUp className="w-5 h-5 text-indigo-500" />
                          推导逻辑
                        </h4>
                        <div className="space-y-4">
                          {caseDetail.analysis.logic_chain.map(
                            (item: any, idx: number) => (
                              <div
                                key={idx}
                                className="bg-white border border-gray-100 rounded-lg p-4 shadow-sm"
                              >
                                <div className="font-bold text-sm text-indigo-900 mb-2">
                                  {item.point}
                                </div>
                                <div className="text-xs text-gray-500 mb-2 italic bg-gray-50 p-2 rounded">
                                  {item.rule}
                                </div>
                                <div className="text-xs text-gray-700">
                                  <MarkdownRenderer content={item.analysis} />
                                </div>
                              </div>
                            ),
                          )}
                        </div>
                      </div>
                    )}

                  {/* Evidence Evaluation */}
                  {caseDetail.analysis.evidence_evaluation && (
                    <div className="grid grid-cols-2 gap-4">
                      <div className="bg-blue-50/50 p-3 rounded-lg border border-blue-100">
                        <h5 className="text-xs font-bold text-blue-900 mb-2">
                          核心优势
                        </h5>
                        <ul className="text-[10px] space-y-1 text-blue-800 list-disc list-inside">
                          {caseDetail.analysis.evidence_evaluation.strengths.map(
                            (s: string, i: number) => (
                              <li key={i}>{s}</li>
                            ),
                          )}
                        </ul>
                      </div>
                      <div className="bg-red-50/50 p-3 rounded-lg border border-red-100">
                        <h5 className="text-xs font-bold text-red-900 mb-2">
                          潜在风险
                        </h5>
                        <ul className="text-[10px] space-y-1 text-red-800 list-disc list-inside">
                          {caseDetail.analysis.evidence_evaluation.weaknesses.map(
                            (w: string, i: number) => (
                              <li key={i}>{w}</li>
                            ),
                          )}
                        </ul>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Conversation */}
              <div>
                <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-gray-500" />
                  对话记录
                </h4>
                <div className="space-y-4">
                  {caseDetail.conversation.map((msg: any, idx: number) => (
                    <div
                      key={idx}
                      className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                      <div
                        className={`max-w-[80%] rounded-lg p-3 text-sm ${
                          msg.role === 'user'
                            ? 'bg-indigo-600 text-white'
                            : 'bg-gray-100 text-gray-800'
                        }`}
                      >
                        <MarkdownRenderer
                          content={
                            typeof msg.content === 'string' ? msg.content : ''
                          }
                          className={
                            msg.role === 'user'
                              ? 'prose-invert text-white'
                              : 'text-gray-800'
                          }
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Similar Cases */}
              {caseDetail.analysis && (
                <div className="border-t pt-6">
                  <SimilarCases
                    query={caseDetail.analysis.summary}
                    caseType={
                      caseDetail.analysis.legal_field ||
                      caseDetail.analysis.legalField
                    }
                  />
                </div>
              )}

              {/* 律师评论区 */}
              <div className="border-t pt-6">
                <CaseComments caseId={selectedCaseId} role="lawyer" />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

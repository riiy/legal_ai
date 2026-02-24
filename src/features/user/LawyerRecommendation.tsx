import { useState, useEffect } from 'react';
import { API_BASE } from '../../utils/api';
import {
  UserCheck,
  MapPin,
  Briefcase,
  Star,
  Award,
  Phone,
  MessageSquare,
  TrendingUp,
  CheckCircle2,
  FileText,
  X,
  Filter,
} from 'lucide-react';
import { useCases } from '../../hooks/useCases';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../../components/ui/select';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface Evidence {
  id: string;
  name: string;
  type: string;
}

interface Analysis {
  winRate: number;
  summary: string;
  verdict: string;
  legalField?: string;
  successJustification?: string[];
}

interface CaseData {
  id?: string;
  conversation: Message[];
  evidence: Evidence[];
  winRate?: number | null;
  analysis?: Analysis;
}

interface RecommendRequest {
  legal_field: string;
  location?: string;
  case_id?: string;
  case_description?: string; // 用于语义匹配
  limit?: number;
}

interface RecommendationExplanation {
  dimension: string;
  score: number;
  weight: number;
  weighted_score: number;
  reason: string;
}

interface Lawyer {
  id: string;
  name: string;
  lawFirm: string;
  specialties: string[];
  experience: number;
  rating: number;
  case_count: number;
  win_rate: number;
  location: string;
  phone: string;
  email: string;
  introduction: string;
  tags: string[] | null;
  verified: boolean;
  isEmailVerified: boolean;
  match_score?: number;
  match_highlights?: string[];
  explanations?: RecommendationExplanation[];
}

interface ClassicCase {
  id: string;
  lawyerId: string;
  title: string;
  summary: string;
  caseType: string;
  clientDemand: string;
  finalResult: string;
  created_at: string;
}

interface LawyerRecommendationProps {
  caseData: CaseData;
  onPrev: () => void;
  onNewCase?: () => void;
}

export function LawyerRecommendation({
  caseData,
  onPrev,
  onNewCase,
}: LawyerRecommendationProps) {
  const [lawyers, setLawyers] = useState<Lawyer[]>([]);
  const [loading, setLoading] = useState(true);
  const [contactedLawyers, setContactedLawyers] = useState<Set<string>>(
    new Set(),
  );
  const [classicCasesLawyer, setClassicCasesLawyer] = useState<Lawyer | null>(
    null,
  );
  const [classicCases, setClassicCases] = useState<ClassicCase[]>([]);
  const [loadingClassicCases, setLoadingClassicCases] = useState(false);
  const { contactLawyer, getContactedLawyers } = useCases();

  // Filter & Sort State
  const [filterFirm, setFilterFirm] = useState<string>('all');
  const [filterLocation, setFilterLocation] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('default');

  // Derive unique options
  const uniqueFirms = Array.from(new Set(lawyers.map(l => l.lawFirm))).filter(
    Boolean,
  );
  const uniqueLocations = Array.from(
    new Set(lawyers.map(l => l.location)),
  ).filter(Boolean);

  // Filter and Sort Logic
  const filteredAndSortedLawyers = [...lawyers]
    .filter(l => filterFirm === 'all' || l.lawFirm === filterFirm)
    .filter(l => filterLocation === 'all' || l.location === filterLocation)
    .sort((a, b) => {
      switch (sortBy) {
        case 'experience':
          return b.experience - a.experience;
        case 'rating':
          return b.rating - a.rating;
        case 'winRate':
          return b.win_rate - a.win_rate;
        default:
          return 0;
      }
    });

  // Load previously contacted lawyers on mount
  useEffect(() => {
    const loadContactedLawyers = async () => {
      if (caseData.id) {
        const lawyerIds = await getContactedLawyers(caseData.id);
        setContactedLawyers(new Set(lawyerIds));
      }
    };
    loadContactedLawyers();
  }, [caseData.id]);

  const getWinRateLabel = (rate: number) => {
    if (rate >= 70) return '较高';
    if (rate >= 50) return '中等';
    return '较低';
  };

  useEffect(() => {
    const fetchLawyers = async () => {
      setLoading(true);
      try {
        const conversationText = caseData.conversation
          .map(m => m.content)
          .join(' ')
          .toLowerCase();

        let legal_field = '民事诉讼';
        if (caseData.analysis?.legalField) {
          legal_field = caseData.analysis.legalField;
        } else if (
          conversationText.includes('健身房') ||
          conversationText.includes('摔伤')
        ) {
          legal_field = '人身损害赔偿';
        } else if (
          conversationText.includes('房东') ||
          conversationText.includes('押金')
        ) {
          legal_field = '房屋租赁纠纷';
        } else if (conversationText.includes('工伤')) {
          legal_field = '劳动工伤';
        }

        const requestBody: RecommendRequest = {
          legal_field,
          case_id: caseData.id || undefined,
          // 传递案情描述用于语义匹配
          case_description:
            caseData.analysis?.summary || conversationText.slice(0, 2000),
        };
        // Use legacy simple object for now to match current state of refactor,
        // but we are preparing the interface.
        // Actually, let's keep the fetch logic compatible with the NEW interface requirements
        // even if the backend might need the 'specialty' param?
        // No, the backend IS updated (previous track). So we MUST send `legal_field`.

        const response = await fetch(`${API_BASE}/api/lawyer/recommend`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(requestBody),
        });

        if (response.ok) {
          const data = await response.json();
          setLawyers(data);
        } else {
          console.error('Failed to fetch lawyers');
        }
      } catch (error) {
        console.error('Error fetching lawyers:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchLawyers();
  }, [caseData]);

  const handleContact = async (lawyer: Lawyer) => {
    if (!caseData.id) {
      alert('请先保存您的案件');
      return;
    }

    if (contactedLawyers.has(lawyer.id)) return;

    try {
      await contactLawyer(caseData.id, lawyer.id);
      setContactedLawyers(prev => new Set(prev).add(lawyer.id));
      alert(
        `联系请求已发送给${lawyer.name}律师。\n\n律师会尽快查阅您的案件并与您联系。`,
      );
    } catch (error) {
      alert('发送联系请求失败，请稍后重试');
    }
  };

  const handleViewClassicCases = async (lawyer: Lawyer) => {
    setClassicCasesLawyer(lawyer);
    setLoadingClassicCases(true);
    try {
      const response = await fetch(
        `${API_BASE}/api/lawyers/${lawyer.id}/classic-cases`,
      );
      if (response.ok) {
        const data = await response.json();
        setClassicCases(data);
      } else {
        setClassicCases([]);
      }
    } catch (error) {
      console.error('Error fetching classic cases:', error);
      setClassicCases([]);
    } finally {
      setLoadingClassicCases(false);
    }
  };

  const closeClassicCasesModal = () => {
    setClassicCasesLawyer(null);
    setClassicCases([]);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-xl shadow-lg p-6 text-white">
        <div className="flex items-center gap-3 mb-3">
          <UserCheck className="w-7 h-7" />
          <h2 className="font-semibold text-xl">专业律师推荐</h2>
        </div>
        <p className="text-blue-100">
          根据您的案件类型和需求，为您推荐以下专业律师。律师将收到您的案件信息，并主动与您联系。
        </p>
      </div>

      {/* Case Win Rate Summary */}
      {((caseData.winRate !== undefined && caseData.winRate !== null) ||
        caseData.analysis) && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">案件胜算分析</h3>
                <p className="text-sm text-gray-500">
                  基于 AI 法律模型的评估结果
                </p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold text-blue-600">
                {caseData.winRate ?? caseData.analysis?.winRate}%
              </div>
              <div className="text-xs text-gray-500 mt-1">
                胜诉可能性：
                {getWinRateLabel(
                  caseData.winRate ?? caseData.analysis?.winRate ?? 0,
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Filters and Sort */}
      {!loading && lawyers.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-4 sm:mb-0">
            <h3 className="text-gray-900 font-semibold flex items-center gap-2">
              <Filter className="w-5 h-5 text-blue-600" />
              筛选与排序
              <span className="text-xs font-normal text-gray-500 ml-2 bg-gray-100 px-2 py-0.5 rounded-full">
                共 {filteredAndSortedLawyers.length} 位律师
              </span>
            </h3>

            {(filterFirm !== 'all' ||
              filterLocation !== 'all' ||
              sortBy !== 'default') && (
              <button
                onClick={() => {
                  setFilterFirm('all');
                  setFilterLocation('all');
                  setSortBy('default');
                }}
                className="text-sm text-gray-500 hover:text-blue-600 flex items-center gap-1 transition-colors self-end sm:self-auto"
              >
                <X className="w-3.5 h-3.5" />
                重置筛选
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-4 sm:mt-0 pt-4 sm:pt-0 sm:border-t-0 border-t border-gray-100">
            {/* Firm Filter */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-gray-500 ml-1">
                所属律所
              </label>
              <Select value={filterFirm} onValueChange={setFilterFirm}>
                <SelectTrigger className="w-full bg-gray-50/50 border-gray-200 hover:bg-white transition-colors">
                  <SelectValue placeholder="所有律所" />
                </SelectTrigger>
                <SelectContent className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors">
                  <SelectItem value="all">所有律所</SelectItem>
                  {uniqueFirms.map(firm => (
                    <SelectItem
                      className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                      key={firm}
                      value={firm}
                    >
                      {firm}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Location Filter */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-gray-500 ml-1">
                执业地区
              </label>
              <Select value={filterLocation} onValueChange={setFilterLocation}>
                <SelectTrigger className="w-full bg-gray-50/50 border-gray-200 hover:bg-white transition-colors">
                  <SelectValue placeholder="所有地区" />
                </SelectTrigger>
                <SelectContent className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors">
                  <SelectItem value="all">所有地区</SelectItem>
                  {uniqueLocations.map(loc => (
                    <SelectItem
                      className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                      key={loc}
                      value={loc}
                    >
                      {loc}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Sort By */}
            <div className="space-y-1.5">
              <label className="text-xs font-medium text-gray-500 ml-1">
                排序方式
              </label>
              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-full bg-gray-50/50 border-gray-200 hover:bg-white transition-colors">
                  <SelectValue placeholder="默认排序" />
                </SelectTrigger>
                <SelectContent className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors">
                  <SelectItem
                    className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                    value="default"
                  >
                    默认智能推荐
                  </SelectItem>
                  <SelectItem
                    className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                    value="experience"
                  >
                    从业年限 (由高到低)
                  </SelectItem>
                  <SelectItem
                    className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                    value="rating"
                  >
                    用户评分 (由高到低)
                  </SelectItem>
                  <SelectItem
                    className="bg-gray-50 border-gray-200 hover:bg-gray-100 transition-colors"
                    value="winRate"
                  >
                    历史胜率 (由高到低)
                  </SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </div>
      )}

      {loading ? (
        <div className="flex justify-center items-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      ) : (
        /* Lawyers List */
        <div className="grid gap-6">
          {filteredAndSortedLawyers.length === 0 ? (
            <div className="text-center py-12 bg-white rounded-xl border border-gray-200">
              <div className="text-gray-500">没有找到符合条件的律师</div>
              <button
                onClick={() => {
                  setFilterFirm('all');
                  setFilterLocation('all');
                }}
                className="mt-2 text-blue-600 hover:text-blue-700 font-medium"
              >
                清除筛选
              </button>
            </div>
          ) : (
            filteredAndSortedLawyers.map(lawyer => (
              <div
                key={lawyer.id}
                className="bg-white rounded-xl shadow-sm border border-gray-200 hover:shadow-md transition-shadow overflow-hidden"
              >
                <div className="p-6">
                  {/* Header */}
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-4">
                      <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center text-white text-xl font-semibold">
                        {lawyer.name.charAt(0)}
                      </div>
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <h3 className="font-semibold text-lg text-gray-900">
                            {lawyer.name}
                          </h3>
                          <div className="flex items-center gap-1 bg-yellow-50 px-2 py-0.5 rounded">
                            <Star className="w-4 h-4 text-yellow-500 fill-yellow-500" />
                            <span className="text-sm font-medium text-yellow-700">
                              {lawyer.rating}
                            </span>
                          </div>
                        </div>
                        <p className="text-sm text-gray-600 mb-2">
                          {lawyer.lawFirm}
                        </p>
                        <div className="flex flex-wrap gap-2">
                          {lawyer.tags?.map((tag, index) => (
                            <span
                              key={index}
                              className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-col items-end gap-2">
                      {lawyer.match_score != null && (
                        <div className="flex items-center gap-1.5 bg-gradient-to-r from-blue-500 to-blue-600 text-white px-3 py-1.5 rounded-full text-sm font-semibold shadow-sm">
                          <TrendingUp className="w-3.5 h-3.5" />
                          匹配度 {lawyer.match_score}%
                        </div>
                      )}
                      {(lawyer.verified || lawyer.isEmailVerified) && (
                        <div className="flex items-center gap-1 bg-blue-50 text-blue-700 px-3 py-1 rounded-full text-xs font-medium">
                          <Award className="w-3 h-3" />
                          已认证
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Stats */}
                  <div className="grid grid-cols-4 gap-4 py-4 border-y border-gray-100">
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1 mb-1">
                        <Briefcase className="w-4 h-4 text-gray-400" />
                      </div>
                      <div className="font-semibold text-gray-900">
                        {lawyer.experience}年
                      </div>
                      <div className="text-xs text-gray-500">执业经验</div>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1 mb-1">
                        <CheckCircle2 className="w-4 h-4 text-gray-400" />
                      </div>
                      <div className="font-semibold text-gray-900">
                        {lawyer.case_count}+
                      </div>
                      <div className="text-xs text-gray-500">办案数量</div>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1 mb-1">
                        <TrendingUp className="w-4 h-4 text-gray-400" />
                      </div>
                      <div className="font-semibold text-green-600">
                        {lawyer.win_rate}%
                      </div>
                      <div className="text-xs text-gray-500">胜诉率</div>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1 mb-1">
                        <MapPin className="w-4 h-4 text-gray-400" />
                      </div>
                      <div className="text-xs font-medium text-gray-900 mt-1">
                        {lawyer.location}
                      </div>
                      <div className="text-xs text-gray-500">执业地点</div>
                    </div>
                  </div>

                  {/* Match Highlights */}
                  {lawyer.match_highlights &&
                    lawyer.match_highlights.length > 0 && (
                      <div className="mt-4 mb-4">
                        <h4 className="text-sm font-medium text-gray-700 mb-2">
                          推荐理由
                        </h4>
                        <div className="flex flex-wrap gap-2">
                          {lawyer.match_highlights.map((highlight, index) => (
                            <span
                              key={index}
                              className="text-xs bg-green-50 text-green-700 px-2.5 py-1 rounded-full flex items-center gap-1"
                            >
                              <CheckCircle2 className="w-3 h-3" />
                              {highlight}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                  {/* Specialty */}
                  <div className="mt-4 mb-4">
                    <h4 className="text-sm font-medium text-gray-700 mb-2">
                      擅长领域
                    </h4>
                    <div className="flex flex-wrap gap-2">
                      {lawyer.specialties?.map((item, index) => (
                        <span
                          key={index}
                          className="text-sm bg-gray-100 text-gray-700 px-3 py-1 rounded-full"
                        >
                          {item}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Introduction */}
                  <div className="mb-4">
                    <h4 className="text-sm font-medium text-gray-700 mb-2">
                      律师简介
                    </h4>
                    <p className="text-sm text-gray-600 leading-relaxed">
                      {lawyer.introduction}
                    </p>
                  </div>

                  {/* Contact */}
                  <div className="flex gap-3 pt-4 border-t border-gray-100">
                    <button
                      onClick={() => handleContact(lawyer)}
                      disabled={contactedLawyers.has(lawyer.id)}
                      className={`flex-1 px-4 py-2.5 rounded-lg transition-colors flex items-center justify-center gap-2 font-medium ${
                        contactedLawyers.has(lawyer.id)
                          ? 'bg-green-100 text-green-700 cursor-default'
                          : 'bg-blue-600 text-white hover:bg-blue-700'
                      }`}
                    >
                      {contactedLawyers.has(lawyer.id) ? (
                        <>
                          <CheckCircle2 className="w-4 h-4" />
                          已发送联系请求
                        </>
                      ) : (
                        <>
                          <MessageSquare className="w-4 h-4" />
                          联系律师
                        </>
                      )}
                    </button>
                    <button className="bg-white border border-gray-300 text-gray-700 px-4 py-2.5 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2">
                      <Phone className="w-4 h-4" />
                      {lawyer.phone}
                    </button>
                    <button
                      onClick={() => handleViewClassicCases(lawyer)}
                      className="bg-white border border-gray-300 text-gray-700 px-4 py-2.5 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2"
                    >
                      <FileText className="w-4 h-4" />
                      经典案例
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
      {/* Info Card */}
      <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
        <div className="flex items-start gap-3">
          <CheckCircle2 className="w-6 h-6 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-medium text-blue-900 mb-2">温馨提示</h3>
            <ul className="text-sm text-blue-800 space-y-1">
              <li>• 建议您与多位律师沟通，选择最适合的代理律师</li>
              <li>• 首次咨询通常免费，可详细说明案情获取专业意见</li>
              <li>• 委托前请明确收费标准和服务内容，签订委托合同</li>
              <li>• 保持与律师的及时沟通，配合提供必要的证据材料</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex gap-3">
        <button
          onClick={onPrev}
          className="px-6 py-3 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
        >
          ← 返回案情分析
        </button>
        {onNewCase && (
          <button
            onClick={onNewCase}
            className="flex-1 px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
          >
            开始新咨询
          </button>
        )}
      </div>

      {/* Classic Cases Modal */}
      {classicCasesLawyer && (
        <div
          className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-6"
          onClick={closeClassicCasesModal}
        >
          <div
            className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
            onClick={e => e.stopPropagation()}
          >
            <div className="p-6 border-b border-gray-200 flex items-center justify-between">
              <div>
                <h3 className="text-xl font-semibold text-gray-900">
                  {classicCasesLawyer.name} 律师的经典案例
                </h3>
                <p className="text-sm text-gray-500 mt-1">
                  {classicCasesLawyer.lawFirm}
                </p>
              </div>
              <button
                onClick={closeClassicCasesModal}
                className="text-gray-500 hover:text-gray-700"
              >
                <X className="w-6 h-6" />
              </button>
            </div>
            <div className="p-6">
              {loadingClassicCases ? (
                <div className="flex justify-center items-center py-12">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                </div>
              ) : classicCases.length === 0 ? (
                <div className="text-center py-12">
                  <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">该律师暂无经典案例</p>
                </div>
              ) : (
                <div className="space-y-6">
                  {classicCases.map(caseItem => (
                    <div
                      key={caseItem.id}
                      className="border border-gray-200 rounded-lg p-5 hover:border-blue-200 transition-colors"
                    >
                      <div className="flex items-center gap-3 mb-3">
                        <h4 className="font-semibold text-gray-900">
                          {caseItem.title}
                        </h4>
                        <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                          {caseItem.caseType}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-4 leading-relaxed">
                        {caseItem.summary}
                      </p>
                      <div className="space-y-3 bg-gray-50 rounded-lg p-4">
                        <div>
                          <span className="text-xs text-gray-500 font-medium">
                            客户诉求
                          </span>
                          <p className="text-sm text-gray-700 mt-1">
                            {caseItem.clientDemand}
                          </p>
                        </div>
                        <div>
                          <span className="text-xs text-gray-500 font-medium">
                            最终结果
                          </span>
                          <p className="text-sm text-green-700 font-medium mt-1">
                            {caseItem.finalResult}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

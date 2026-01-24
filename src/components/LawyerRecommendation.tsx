import { useState } from 'react';
import {
  UserCheck,
  MapPin,
  Briefcase,
  Star,
  Award,
  Phone,
  Mail,
  MessageSquare,
  TrendingUp,
  CheckCircle2,
} from 'lucide-react';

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
}

interface CaseData {
  conversation: Message[];
  evidence: Evidence[];
  analysis?: Analysis;
}

interface Lawyer {
  id: string;
  name: string;
  firm: string;
  specialty: string[];
  experience: number;
  rating: number;
  cases: number;
  winRate: number;
  location: string;
  phone: string;
  email: string;
  introduction: string;
  tags: string[];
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
  const [selectedLawyer, setSelectedLawyer] = useState<string | null>(null);

  // Generate lawyer recommendations based on case type
  const getLawyers = (): Lawyer[] => {
    const conversationText = caseData.conversation
      .map((m) => m.content)
      .join(' ')
      .toLowerCase();

    let specialty = '民事诉讼';
    if (conversationText.includes('健身房') || conversationText.includes('摔伤')) {
      specialty = '人身损害赔偿';
    } else if (conversationText.includes('房东') || conversationText.includes('押金')) {
      specialty = '房屋租赁纠纷';
    } else if (conversationText.includes('工伤')) {
      specialty = '劳动工伤';
    }

    return [
      {
        id: '1',
        name: '张明律师',
        firm: '北京德恒律师事务所',
        specialty: [specialty, '合同纠纷', '民事诉讼'],
        experience: 12,
        rating: 4.9,
        cases: 230,
        winRate: 88,
        location: '北京市朝阳区',
        phone: '138-0000-1234',
        email: 'zhangming@example.com',
        introduction: `擅长处理各类民事纠纷案件，特别是${specialty}领域有丰富经验。曾成功代理多起标的额较大的案件，为当事人争取到最大利益。执业理念：专业、高效、负责。`,
        tags: ['响应快', '经验丰富', '胜率高'],
      },
      {
        id: '2',
        name: '李慧律师',
        firm: '盈科律师事务所',
        specialty: [specialty, '侵权责任', '消费者权益'],
        experience: 8,
        rating: 4.8,
        cases: 156,
        winRate: 85,
        location: '北京市海淀区',
        phone: '139-0000-5678',
        email: 'lihui@example.com',
        introduction: `专注于${specialty}及相关领域，善于通过调解和诉讼相结合的方式为当事人解决问题。注重与客户的沟通，会根据案件情况制定最优策略。`,
        tags: ['善于沟通', '收费合理', '专业细致'],
      },
      {
        id: '3',
        name: '王强律师',
        firm: '中伦律师事务所',
        specialty: [specialty, '民商事诉讼', '法律顾问'],
        experience: 15,
        rating: 4.9,
        cases: 310,
        winRate: 90,
        location: '北京市东城区',
        phone: '136-0000-9012',
        email: 'wangqiang@example.com',
        introduction: `资深律师，在${specialty}领域深耕多年。曾在多家知名律所执业，积累了丰富的诉讼经验和人脉资源。注重案件质量，追求最佳效果。`,
        tags: ['资深专业', '人脉广', '办案严谨'],
      },
      {
        id: '4',
        name: '陈晨律师',
        firm: '金杜律师事务所',
        specialty: [specialty, '民事调解', '法律咨询'],
        experience: 6,
        rating: 4.7,
        cases: 98,
        winRate: 82,
        location: '北京市西城区',
        phone: '137-0000-3456',
        email: 'chenchen@example.com',
        introduction: `年轻律师中的佼佼者，思维活跃，善于运用新方法解决传统问题。在${specialty}方面有独到见解，能够从多角度分析案件，为当事人提供创新性解决方案。`,
        tags: ['思路清晰', '服务贴心', '性价比高'],
      },
    ];
  };

  const lawyers = getLawyers();

  const handleContact = (lawyer: Lawyer) => {
    setSelectedLawyer(lawyer.id);
    // In real app, this would open a contact form or messaging interface
    alert(`正在连接${lawyer.name}...\n\n您的案件信息将被发送给律师，律师会尽快与您联系。`);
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

      {/* Lawyers List */}
      <div className="grid gap-6">
        {lawyers.map((lawyer) => (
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
                    <p className="text-sm text-gray-600 mb-2">{lawyer.firm}</p>
                    <div className="flex flex-wrap gap-2">
                      {lawyer.tags.map((tag, index) => (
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

                {lawyer.id === '1' && (
                  <div className="flex items-center gap-1 bg-red-50 text-red-700 px-3 py-1 rounded-full text-xs font-medium">
                    <Award className="w-3 h-3" />
                    推荐
                  </div>
                )}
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
                    {lawyer.cases}+
                  </div>
                  <div className="text-xs text-gray-500">办案数量</div>
                </div>
                <div className="text-center">
                  <div className="flex items-center justify-center gap-1 mb-1">
                    <TrendingUp className="w-4 h-4 text-gray-400" />
                  </div>
                  <div className="font-semibold text-green-600">
                    {lawyer.winRate}%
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

              {/* Specialty */}
              <div className="mt-4 mb-4">
                <h4 className="text-sm font-medium text-gray-700 mb-2">
                  擅长领域
                </h4>
                <div className="flex flex-wrap gap-2">
                  {lawyer.specialty.map((item, index) => (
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
                  className="flex-1 bg-blue-600 text-white px-4 py-2.5 rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center gap-2 font-medium"
                >
                  <MessageSquare className="w-4 h-4" />
                  联系律师
                </button>
                <button className="bg-white border border-gray-300 text-gray-700 px-4 py-2.5 rounded-lg hover:bg-gray-50 transition-colors flex items-center gap-2">
                  <Phone className="w-4 h-4" />
                  {lawyer.phone}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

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
    </div>
  );
}
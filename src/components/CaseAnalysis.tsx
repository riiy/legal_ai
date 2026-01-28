import { useEffect, useState } from 'react';
import {
  FileText,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock,
  DollarSign,
  Scale,
  Loader2,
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
  legalField?: string;
  successJustification?: string[];
}

interface CaseData {
  conversation: Message[];
  evidence: Evidence[];
  analysis?: Analysis;
}

interface CaseAnalysisProps {
  caseData: CaseData;
  onUpdateAnalysis: (analysis: Analysis) => void;
  onNext: () => void;
  onPrev: () => void;
}

export function CaseAnalysis({
  caseData,
  onUpdateAnalysis,
  onNext,
  onPrev,
}: CaseAnalysisProps) {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showVerdict, setShowVerdict] = useState(false);

  useEffect(() => {
    if (!caseData.analysis) {
      performAnalysis();
    }
  }, []);

  const performAnalysis = () => {
    setIsAnalyzing(true);

    // Simulate AI analysis
    setTimeout(() => {
      const conversationText = caseData.conversation
        .map((m) => m.content)
        .join(' ')
        .toLowerCase();

      let winRate = 65;
      let summary = '';
      let verdict = '';
      let caseType = '一般侵权';

      // Determine case type and generate analysis
      if (conversationText.includes('健身房') || conversationText.includes('摔伤')) {
        caseType = '人身损害赔偿';
        winRate = 70;
        summary = `根据您提供的信息，这是一起典型的公共场所人身损害赔偿案件。健身房作为经营场所，负有安全保障义务。如果事故是由于健身房设施缺陷、地面湿滑未及时清理、或缺少必要的安全警示导致，健身房应当承担相应的赔偿责任。

关键法律依据：
• 《民法典》第1198条：宾馆、商场、银行、车站、机场、体育场馆、娱乐场所等经营场所、公共场所的经营者、管理者或者群众性活动的组织者，未尽到安全保障义务，造成他人损害的，应当承担侵权责任。

您的优势：
• 有明确的受伤事实和医疗记录
• 事故发生在健身房经营场所内
• 健身房负有法定安全保障义务

需要注意：
• 需证明健身房存在过错（如设施缺陷、管理疏漏）
• 如您自身存在不当行为，可能影响责任比例
• 及时固定证据，特别是现场监控录像`;

        verdict = `民事判决书

案号：（2026）京0105民初XXXX号

原告：[您的姓名]
被告：[健身房名称]

本院认为：

一、关于责任认定
被告作为健身房经营者，依据《中华人民共和国民法典》第1198条之规定，对进入其经营场所的顾客负有安全保障义务。经查，事故发生时，被告健身房[存在设施维护不当/地面湿滑未及时清理/缺少安全警示]等情形，未尽到合理的安全保障义务，对原告的损害后果应承担主要责任。

原告在使用健身设施时，亦应尽到必要的注意义务。综合考虑双方过错程度，本院认定被告承担70%的赔偿责任，原告自负30%。

二、关于赔偿项目
1. 医疗费：根据原告提交的医疗票据，共计￥XX,XXX元
2. 误工费：根据原告工资水平及误工时间，计算为￥XX,XXX元
3. 护理费：￥X,XXX元
4. 营养费：￥X,XXX元
5. 交通费：￥XXX元
6. 精神损害抚慰金：考虑到原告受伤程度，酌定￥X,XXX元

上述费用合计￥XX,XXX元，由被告承担70%，即￥XX,XXX元。

判决如下：
被告[健身房名称]于本判决生效之日起十日内赔偿原告[您的姓名]各项损失共计人民币XX,XXX元。

如未按本判决指定的期间履行给付金钱义务，应当依照《中华人民共和国民事诉讼法》第二百六十条之规定，加倍支付迟延履行期间的债务利息。`;
      } else if (conversationText.includes('房东') || conversationText.includes('押金')) {
        caseType = '租赁合同纠纷';
        winRate = 75;
        summary = `这是一起房屋租赁押金返还纠纷。根据法律规定，除非房屋存在非正常损坏或承租人违约，否则房东应当全额退还押金。

关键法律依据：
• 《民法典》第394条、第704条：租赁合同终止时，出租人应当返还押金
• 举证责任：房东主张扣押金需要举证证明房屋受损或承租人违约

您的优势：
• 有租赁合同作为依据
• 有入住和退租时的照片对比
• 举证责任主要在房东一方

建议：
• 保留所有与房东的沟通记录
• 整理入住和退租时的房屋状况证据
• 可先通过居委会或街道办调解
• 金额不大时可考虑小额诉讼程序，更快捷`;

        verdict = `民事判决书

案号：（2026）京0108民初XXXX号

原告：[您的姓名]
被告：[房东姓名]

本院认为：

原、被告之间的房屋租赁合同关系合法有效。原告已按约履行租赁期间的各项义务并于租期届满后交还房屋，被告应当按照合同约定返还押金。

被告辩称房屋存在损坏而拒绝退还押金，但未能提供充分证据证明损坏系原告造成且超出正常使用磨损范围。根据"谁主张，谁举证"的原则，被告应对其主张承担举证责任。现被告举证不能，应承担不利后果。

依照《中华人民共和国民法典》第五百零九条、第七百零四条、第七百一十一条之规定，判决如下：

被告[房东姓名]于本判决生效之日起十日内返还原告[您的姓名]租房押金人民币XX,XXX元。

案件受理费XXX元，由被告负担。`;
      } else {
        summary = `根据您提供的案情信息和证据材料，AI已完成初步分析。

案件性质：${caseType}案件

案情要点：
• 事实清楚，证据相对充分
• 法律关系明确
• 诉讼请求合理

胜诉可能性分析：
综合考虑事实认定、证据效力、法律适用等因素，您的案件具有较好的胜诉基础。建议在专业律师指导下进一步完善证据链，提高胜诉把握。

风险提示：
• 注意诉讼时效（一般为3年）
• 保全关键证据
• 评估诉讼成本与预期收益`;

        verdict = `民事判决书

案号：（2026）京XXXX民初XXXX号

原告：[您的姓名]
被告：[对方名称]

本院认为：
[案件事实经过]

根据原、被告的诉辩主张及举证情况，本院认定如下事实：
[事实认定]

本院认为，本案的争议焦点为：
[争议焦点分析]

依照相关法律规定，判决如下：
[判决主文]

案件受理费XXX元，由[责任方]负担。

如不服本判决，可在判决书送达之日起十五日内向本院递交上诉状，上诉于XX市中级人民法院。`;
      }

      const analysis: Analysis = {
        winRate,
        summary,
        verdict,
        legalField: caseType,
        successJustification: [
          "关键法律依据明确，符合当前民法典及司法解释相关规定",
          "案件基本事实描述清晰，核心证据（合同/收据）支撑力较强",
          "属于平台高频处理案件类型，AI模型匹配度较高"
        ]
      };

      onUpdateAnalysis(analysis);
      setIsAnalyzing(false);
    }, 2500);
  };

  const getWinRateColor = (rate: number) => {
    if (rate >= 70) return 'text-green-600';
    if (rate >= 50) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getWinRateLabel = (rate: number) => {
    if (rate >= 70) return '较高';
    if (rate >= 50) return '中等';
    return '较低';
  };

  if (isAnalyzing) {
    return (
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-12">
        <div className="flex flex-col items-center justify-center">
          <Loader2 className="w-16 h-16 text-blue-600 animate-spin mb-4" />
          <h3 className="font-semibold text-gray-900 mb-2">AI正在分析您的案情</h3>
          <p className="text-sm text-gray-600 text-center">
            正在综合您的描述和证据材料，生成专业的法律分析报告...
          </p>
          <div className="mt-6 w-full max-w-md">
            <div className="space-y-2 text-sm text-gray-500">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" />
                <span>分析案件类型和适用法律</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" />
                <span>评估证据效力和完整性</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" />
                <span>计算胜诉概率</span>
              </div>
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" />
                <span>生成模拟判决书</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!caseData.analysis) return null;

  return (
    <div className="space-y-6">
      {/* Win Rate Card */}
      <div className="bg-gradient-to-br from-blue-600 to-blue-700 rounded-xl shadow-lg p-8 text-white">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Scale className="w-6 h-6" />
              <h2 className="font-semibold text-lg">案件胜算分析</h2>
              {caseData.analysis.legalField && (
                <span className="px-2 py-0.5 bg-white/20 rounded text-xs font-medium border border-white/30 ml-2">
                  {caseData.analysis.legalField}
                </span>
              )}
            </div>
            <p className="text-blue-100 text-sm">基于AI法律模型综合评估</p>
          </div>
          <div className="text-right">
            <div className="text-5xl font-bold mb-1">
              {caseData.analysis.winRate}%
            </div>
            <div className="text-blue-100">
              胜诉可能性：{getWinRateLabel(caseData.analysis.winRate)}
            </div>
          </div>
        </div>

        <div className="mt-6 bg-white/10 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <TrendingUp className="w-5 h-5 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm text-blue-50 mb-2">
                该评估综合考虑了案件事实、证据强度、法律适用、司法实践等多个维度。实际结果可能受到具体审理法院、法官自由裁量等因素影响。
              </p>
              {caseData.analysis.successJustification && caseData.analysis.successJustification.length > 0 && (
                <ul className="mt-3 space-y-2 border-t border-white/10 pt-3">
                  {caseData.analysis.successJustification.map((item, idx) => (
                    <li key={idx} className="text-xs text-blue-100 flex items-start gap-2">
                      <div className="w-1.5 h-1.5 bg-blue-400 rounded-full mt-1 flex-shrink-0" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Analysis Summary */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-center gap-2 mb-4">
          <FileText className="w-6 h-6 text-blue-600" />
          <h2 className="font-semibold text-gray-900">案情分析报告</h2>
        </div>

        <div className="prose max-w-none">
          <div className="whitespace-pre-wrap text-gray-700 leading-relaxed">
            {caseData.analysis.summary}
          </div>
        </div>

        {/* Key Points */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <CheckCircle className="w-5 h-5 text-green-600" />
              <h4 className="font-medium text-green-900">证据充分</h4>
            </div>
            <p className="text-sm text-green-700">
              已提交{caseData.evidence.length}项证据材料
            </p>
          </div>

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <Clock className="w-5 h-5 text-blue-600" />
              <h4 className="font-medium text-blue-900">预计周期</h4>
            </div>
            <p className="text-sm text-blue-700">一审约3-6个月</p>
          </div>

          <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <DollarSign className="w-5 h-5 text-purple-600" />
              <h4 className="font-medium text-purple-900">诉讼成本</h4>
            </div>
            <p className="text-sm text-purple-700">评估中等水平</p>
          </div>
        </div>
      </div>

      {/* Simulated Verdict */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-6 h-6 text-amber-600" />
            <h2 className="font-semibold text-gray-900">模拟判决书</h2>
          </div>
          <button
            onClick={() => setShowVerdict(!showVerdict)}
            className="text-sm text-blue-600 hover:text-blue-700 font-medium"
          >
            {showVerdict ? '收起' : '展开查看'}
          </button>
        </div>

        <p className="text-sm text-gray-600 mb-4">
          以下判决书由AI根据类似案例生成，仅供参考。实际判决结果以法院裁定为准。
        </p>

        {showVerdict && (
          <div className="bg-gray-50 rounded-lg p-6 border border-gray-200">
            <div className="whitespace-pre-wrap text-sm text-gray-800 font-mono leading-relaxed">
              {caseData.analysis.verdict}
            </div>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex gap-3">
        <button
          onClick={onPrev}
          className="px-6 py-3 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors"
        >
          ← 上一步
        </button>
        <button
          onClick={onNext}
          className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
        >
          查看律师推荐 →
        </button>
      </div>
    </div>
  );
}

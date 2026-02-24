import { useEffect, useState, useRef } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import {
  FileText,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Clock,
  DollarSign,
  Loader2,
} from 'lucide-react';
import logoImg from '../../assets/logo.png';

import { API_BASE } from '../../utils/api';
import { SimilarCases } from './SimilarCases';
import { MarkdownRenderer } from '../../components/shared/MarkdownRenderer';
import { CaseData, Analysis } from '../../types/case';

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
  const { session } = useAuth();
  const [isAnalyzing, setIsAnalyzing] = useState(
    !caseData.analysis && !caseData.winRate,
  );
  const [showVerdict, setShowVerdict] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 使用 useRef 跟踪是否已执行分析，避免重复调用
  const hasAnalyzedRef = useRef(false);

  useEffect(() => {
    if (!caseData.analysis && !caseData.winRate && !hasAnalyzedRef.current) {
      hasAnalyzedRef.current = true;
      performAnalysis();
    }
  }, [caseData.id]); // 只在 caseData.id 变化时重新检查

  const performAnalysis = async () => {
    if (!caseData.id || !session) return;

    setIsAnalyzing(true);
    setError(null);

    try {
      const response = await fetch(
        `${API_BASE}/api/cases/${caseData.id}/report`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${session.access_token}`,
          },
        },
      );

      if (!response.ok) {
        throw new Error('分析失败，请稍后重试');
      }

      const data = await response.json();

      const analysis: Analysis = {
        title: data.title,
        winRate:
          typeof data.win_rate === 'string'
            ? parseInt(data.win_rate)
            : data.win_rate,
        summary: data.summary,
        verdict:
          data.verdict_forecast || data.verdict_prediction || data.verdict,
        detailedVerdict: data.detailed_verdict,
        legalField: data.legal_field,
        disputeFocus: data.dispute_focus,
        logicChain: data.logic_chain,
        evidenceEvaluation: data.evidence_evaluation
          ? {
              strengths: data.evidence_evaluation.strengths,
              weaknesses: data.evidence_evaluation.weaknesses,
              successJustification:
                data.evidence_evaluation.success_justification,
            }
          : undefined,
        successJustification:
          data.evidence_evaluation?.success_justification ||
          data.success_justification ||
          [],
        nextSteps: data.next_steps || [],
        analysis: data.analysis,
        disclaimer: data.disclaimer,
      };

      onUpdateAnalysis(analysis);
    } catch (err) {
      console.error('Analysis failed:', err);
      setError(err instanceof Error ? err.message : '分析过程中发生错误');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const [isGeneratingVerdict, setIsGeneratingVerdict] = useState(false);
  const [verdictError, setVerdictError] = useState<string | null>(null);

  const generateDetailedVerdict = async () => {
    if (!caseData.id || !session) return;

    // Confirm with user about points
    if (!window.confirm('生成详细的模拟判决书将消耗50积分，是否继续？')) {
      return;
    }

    setIsGeneratingVerdict(true);
    setVerdictError(null);

    try {
      const response = await fetch(
        `${API_BASE}/api/cases/${caseData.id}/verdict`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${session.access_token}`,
          },
        },
      );

      if (response.status === 402) {
        const errorData = await response.json();
        throw new Error(errorData.detail || '积分不足，请先获取积分');
      }

      if (!response.ok) {
        throw new Error('生成判决书失败');
      }

      const data = await response.json();

      // Update local analysis state via parent callback
      if (caseData.analysis) {
        const updatedAnalysis: Analysis = {
          ...caseData.analysis,
          detailedVerdict: data.verdict,
        };
        onUpdateAnalysis(updatedAnalysis);
      }

      setShowVerdict(true);
    } catch (err) {
      console.error('Verdict generation failed:', err);
      setVerdictError(
        err instanceof Error ? err.message : '生成过程中发生错误',
      );
      alert(err instanceof Error ? err.message : '生成过程中发生错误');
    } finally {
      setIsGeneratingVerdict(false);
    }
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
          <h3 className="font-semibold text-gray-900 mb-2">
            AI正在分析您的案情
          </h3>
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

  if (error) {
    return (
      <div className="bg-white rounded-xl shadow-sm border border-red-200 p-12 text-center">
        <AlertTriangle className="w-12 h-12 text-red-600 mx-auto mb-4" />
        <h3 className="font-semibold text-gray-900 mb-2">分析失败</h3>
        <p className="text-gray-600 mb-6">{error}</p>
        <div className="flex justify-center gap-4">
          <button
            onClick={onPrev}
            className="px-6 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            返回
          </button>
          <button
            onClick={performAnalysis}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            重试
          </button>
        </div>
      </div>
    );
  }

  // Allow display if either analysis or top-level winRate is present
  if (
    !caseData.analysis &&
    (caseData.winRate === undefined || caseData.winRate === null)
  )
    return null;

  const displayWinRate = caseData.winRate ?? caseData.analysis?.winRate ?? 0;

  return (
    <div className="space-y-6">
      {/* Win Rate Card */}
      <div className="bg-gradient-to-br from-blue-600 to-blue-700 rounded-xl shadow-lg p-8 text-white">
        <div className="flex items-center justify-between">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <img src={logoImg} alt="AI法律助手" className="w-6 h-6 rounded" />
              <h2 className="font-semibold text-lg">案件胜算分析</h2>
              {caseData.analysis?.legalField && (
                <span className="px-2 py-0.5 bg-white/20 rounded text-xs font-medium border border-white/30 ml-2">
                  {caseData.analysis.legalField}
                </span>
              )}
            </div>
            <p className="text-blue-100 text-sm">基于AI法律模型综合评估</p>
          </div>
          <div className="text-right">
            <div className="text-5xl font-bold mb-1">{displayWinRate}%</div>
            <div className="text-blue-100">
              胜诉可能性：{getWinRateLabel(displayWinRate)}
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
              {caseData.analysis?.analysis && (
                <div className="mt-3 border-t border-white/10 pt-3 text-sm text-blue-50 leading-relaxed font-light">
                  <MarkdownRenderer
                    content={caseData.analysis.analysis}
                    className="prose-invert text-blue-50"
                  />
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Analysis Summary */}
      {caseData.analysis && (
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center gap-2 mb-4">
            <FileText className="w-6 h-6 text-blue-600" />
            <h2 className="font-semibold text-gray-900">案情分析报告</h2>
          </div>

          <div className="prose max-w-none mb-6">
            <MarkdownRenderer
              content={caseData.analysis.summary}
              className="text-gray-700 leading-relaxed"
            />
          </div>

          {/* Dispute Focus */}
          {caseData.analysis.disputeFocus &&
            caseData.analysis.disputeFocus.length > 0 && (
              <div className="mb-8">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-amber-500" />
                  本案争议焦点
                </h3>
                <div className="space-y-3">
                  {caseData.analysis.disputeFocus.map((focus, idx) => (
                    <div
                      key={idx}
                      className="bg-amber-50 border-l-4 border-amber-400 p-4 rounded-r-lg"
                    >
                      <p className="text-sm text-amber-900 font-medium">
                        焦点 {idx + 1}：{focus}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}

          {/* Logic Chain */}
          {caseData.analysis.logicChain &&
            caseData.analysis.logicChain.length > 0 && (
              <div className="mb-8">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-blue-500" />
                  法律推导逻辑
                </h3>
                <div className="space-y-6">
                  {caseData.analysis.logicChain.map((item, idx) => (
                    <div
                      key={idx}
                      className="relative pl-8 border-l-2 border-blue-100 pb-2"
                    >
                      <div className="absolute left-[-9px] top-0 w-4 h-4 rounded-full bg-blue-600 border-2 border-white" />
                      <div className="bg-white border border-gray-100 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
                        <h4 className="font-bold text-blue-900 mb-2">
                          {item.point}
                        </h4>
                        <div className="bg-gray-50 rounded-lg p-3 mb-3 border border-gray-100">
                          <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-1">
                            法律依据
                          </p>
                          <p className="text-sm text-gray-800 leading-relaxed italic">
                            {item.rule}
                          </p>
                        </div>
                        <div className="text-sm text-gray-700 leading-relaxed">
                          <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-1">
                            法理分析
                          </p>
                          <MarkdownRenderer content={item.analysis} />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

          {/* Evidence and Strategy */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            {/* Strengths & Weaknesses */}
            <div className="space-y-4">
              {caseData.analysis.evidenceEvaluation?.strengths &&
                caseData.analysis.evidenceEvaluation.strengths.length > 0 && (
                  <div className="bg-blue-50/50 rounded-xl p-5 border border-blue-100">
                    <h3 className="font-bold text-blue-900 mb-3 flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-blue-600" />
                      本案优势 (证据/法理)
                    </h3>
                    <ul className="space-y-3">
                      {caseData.analysis.evidenceEvaluation.strengths.map(
                        (item, idx) => (
                          <li
                            key={idx}
                            className="flex items-start gap-2 text-sm text-gray-700"
                          >
                            <span className="text-blue-500 mt-1 font-bold">
                              ✓
                            </span>
                            <span>{item}</span>
                          </li>
                        ),
                      )}
                    </ul>
                  </div>
                )}

              {caseData.analysis.evidenceEvaluation?.weaknesses &&
                caseData.analysis.evidenceEvaluation.weaknesses.length > 0 && (
                  <div className="bg-red-50/50 rounded-xl p-5 border border-red-100">
                    <h3 className="font-bold text-red-900 mb-3 flex items-center gap-2">
                      <AlertTriangle className="w-5 h-5 text-red-600" />
                      潜在风险/弱点
                    </h3>
                    <ul className="space-y-3">
                      {caseData.analysis.evidenceEvaluation.weaknesses.map(
                        (item, idx) => (
                          <li
                            key={idx}
                            className="flex items-start gap-2 text-sm text-gray-700"
                          >
                            <span className="text-red-500 mt-1 font-bold">
                              !
                            </span>
                            <span>{item}</span>
                          </li>
                        ),
                      )}
                    </ul>
                  </div>
                )}
            </div>

            {/* Success Justification and Next Steps */}
            <div className="space-y-4">
              {caseData.analysis.evidenceEvaluation?.successJustification &&
                caseData.analysis.evidenceEvaluation.successJustification
                  .length > 0 && (
                  <div className="bg-green-50/50 rounded-xl p-5 border border-green-100">
                    <h3 className="font-bold text-green-900 mb-3 flex items-center gap-2">
                      <TrendingUp className="w-5 h-5 text-green-600" />
                      胜诉概率支撑
                    </h3>
                    <ul className="space-y-3">
                      {caseData.analysis.evidenceEvaluation.successJustification.map(
                        (item, idx) => (
                          <li
                            key={idx}
                            className="flex items-start gap-2 text-sm text-gray-700"
                          >
                            <span className="text-green-500 mt-1">•</span>
                            <span>{item}</span>
                          </li>
                        ),
                      )}
                    </ul>
                  </div>
                )}

              {caseData.analysis.nextSteps &&
                caseData.analysis.nextSteps.length > 0 && (
                  <div className="bg-gray-50 rounded-xl p-5 border border-gray-200">
                    <h3 className="font-bold text-gray-900 mb-3 flex items-center gap-2">
                      <Clock className="w-5 h-5 text-gray-600" />
                      后续行动建议
                    </h3>
                    <ul className="space-y-3">
                      {caseData.analysis.nextSteps.map((item, idx) => (
                        <li
                          key={idx}
                          className="flex items-start gap-2 text-sm text-gray-700"
                        >
                          <span className="w-5 h-5 bg-gray-200 text-gray-600 rounded-full flex items-center justify-center text-xs flex-shrink-0 mt-0.5 font-bold">
                            {idx + 1}
                          </span>
                          <span>{item}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
            </div>
          </div>

          {/* Disclaimer if available */}
          {caseData.analysis.disclaimer && (
            <div className="mb-6 p-4 bg-gray-50 rounded-lg border border-gray-100 italic text-xs text-gray-500">
              {caseData.analysis.disclaimer}
            </div>
          )}

          {/* Key Points */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <CheckCircle className="w-5 h-5 text-gray-600" />
                <h4 className="font-medium text-gray-900">证据充分</h4>
              </div>
              <p className="text-sm text-gray-700">
                已提交{caseData.evidence.length}项证据材料
              </p>
            </div>

            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Clock className="w-5 h-5 text-gray-600" />
                <h4 className="font-medium text-gray-900">预计周期</h4>
              </div>
              <p className="text-sm text-gray-700">一审约3-6个月</p>
            </div>

            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <DollarSign className="w-5 h-5 text-gray-600" />
                <h4 className="font-medium text-gray-900">诉讼成本</h4>
              </div>
              <p className="text-sm text-gray-700">评估中等水平</p>
            </div>
          </div>
        </div>
      )}

      {/* Simulated Verdict */}
      {caseData.analysis && (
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
              {caseData.analysis.detailedVerdict ? (
                <MarkdownRenderer
                  content={caseData.analysis.detailedVerdict}
                  className="text-sm text-gray-800 font-mono leading-relaxed"
                />
              ) : (
                <div className="text-center py-8">
                  <AlertTriangle className="w-12 h-12 text-blue-500 mx-auto mb-3 opacity-50" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">
                    生成详细模拟判决书
                  </h3>
                  <p className="text-gray-500 mb-6 max-w-md mx-auto">
                    AI将扮演法官角色，基于您的案情生成一份完整的民事判决书，包含法理分析、判决结果等详细内容。
                  </p>
                  <div className="flex flex-col items-center gap-2">
                    <button
                      onClick={generateDetailedVerdict}
                      disabled={isGeneratingVerdict}
                      className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                      {isGeneratingVerdict ? (
                        <>
                          <Loader2 className="w-4 h-4 animate-spin" />
                          正在撰写判决书...
                        </>
                      ) : (
                        <>
                          <FileText className="w-4 h-4" />
                          生成判决书 (50积分)
                        </>
                      )}
                    </button>
                    {verdictError && (
                      <p className="text-sm text-red-600 mt-2">
                        {verdictError}
                      </p>
                    )}
                  </div>
                </div>
              )}

              {!caseData.analysis.detailedVerdict && (
                <div className="mt-8 pt-6 border-t border-gray-200">
                  <h4 className="text-sm font-medium text-gray-700 mb-3">
                    简要判决预测
                  </h4>
                  <MarkdownRenderer
                    content={(
                      caseData.analysis.verdict ||
                      caseData.analysis.verdictPrediction ||
                      ''
                    ).replace(/\n/g, '\n\n')}
                    className="text-sm text-gray-600 font-mono leading-relaxed opacity-75"
                  />
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Similar Cases */}
      {caseData.analysis && (
        <SimilarCases
          query={caseData.analysis.summary}
          caseType={caseData.analysis.legalField}
        />
      )}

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

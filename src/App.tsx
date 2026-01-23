import { useState } from 'react';
import { StepIndicator } from './components/StepIndicator';
import { ProblemDescription } from './components/ProblemDescription';
import { EvidenceSubmission } from './components/EvidenceSubmission';
import { CaseAnalysis } from './components/CaseAnalysis';
import { LawyerRecommendation } from './components/LawyerRecommendation';
import { Scale } from 'lucide-react';

interface CaseData {
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: Array<{ id: string; name: string; type: string; file?: File }>;
  analysis?: {
    winRate: number;
    summary: string;
    verdict: string;
  };
}

export default function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [caseData, setCaseData] = useState<CaseData>({
    conversation: [],
    evidence: [],
  });

  const steps = [
    { number: 1, title: '描述问题' },
    { number: 2, title: '提交证据' },
    { number: 3, title: '分析案情' },
    { number: 4, title: '推荐律师' },
  ];

  const handleNextStep = () => {
    if (currentStep < 4) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handlePrevStep = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const updateCaseData = (data: Partial<CaseData>) => {
    setCaseData(prev => ({ ...prev, ...data }));
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
              <Scale className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="font-semibold text-gray-900">AI法律助手</h1>
              <p className="text-sm text-gray-500">智能法律咨询服务</p>
            </div>
          </div>
        </div>
      </header>

      {/* Step Indicator */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-6 py-6">
          <StepIndicator steps={steps} currentStep={currentStep} />
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-6 py-8">
        {currentStep === 1 && (
          <ProblemDescription
            conversation={caseData.conversation}
            onUpdateConversation={(conversation) =>
              updateCaseData({ conversation })
            }
            onNext={handleNextStep}
          />
        )}
        {currentStep === 2 && (
          <EvidenceSubmission
            evidence={caseData.evidence}
            conversation={caseData.conversation}
            onUpdateEvidence={(evidence) => updateCaseData({ evidence })}
            onNext={handleNextStep}
            onPrev={handlePrevStep}
          />
        )}
        {currentStep === 3 && (
          <CaseAnalysis
            caseData={caseData}
            onUpdateAnalysis={(analysis) => updateCaseData({ analysis })}
            onNext={handleNextStep}
            onPrev={handlePrevStep}
          />
        )}
        {currentStep === 4 && (
          <LawyerRecommendation
            caseData={caseData}
            onPrev={handlePrevStep}
          />
        )}
      </main>
    </div>
  );
}

import { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { useCases } from '../../hooks/useCases';
import { useConversations } from '../../hooks/useMessages';
import { AppHeader } from '../../components/shared/AppHeader';
import { StepIndicator } from './StepIndicator';
import { ProblemDescription } from './ProblemDescription';
import { EvidenceSubmission } from './EvidenceSubmission';
import { CaseAnalysis } from './CaseAnalysis';
import { LawyerRecommendation } from './LawyerRecommendation';
import { UserProfile } from './UserProfile';
import { CaseData } from '../../types/case';

const STEPS = [
  { number: 1, title: '描述问题' },
  { number: 2, title: '提交证据' },
  { number: 3, title: '分析案情' },
  { number: 4, title: '推荐律师' },
];

export function MainApp() {
  const { user, logout, session } = useAuth();
  const { cases, saveCase, deleteCase, updateCaseStatus, isLoading } =
    useCases();
  const {
    conversations,
    totalUnread,
    isLoading: convLoading,
  } = useConversations('user', session?.access_token ?? null);

  const [currentStep, setCurrentStep] = useState(1);
  const [activeTab, setActiveTab] = useState<
    'consult' | 'cases' | 'points' | 'messages' | 'progress'
  >('consult');
  const [caseData, setCaseData] = useState<CaseData>({
    conversation: [],
    evidence: [],
    evidenceChecklist: [],
  });

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [currentStep]);

  const handleNextStep = async () => {
    if (currentStep < 4) {
      await saveCaseToCloud();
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

  const saveCaseToCloud = async () => {
    if (!user) return;

    try {
      const caseToSave: CaseData = {
        ...caseData,
        id: caseData.id || crypto.randomUUID(),
        createdAt: caseData.createdAt || new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        status: currentStep === 4 ? 'completed' : 'draft',
      };

      const savedId = await saveCase(caseToSave);
      setCaseData(prev => ({ ...prev, id: savedId }));
    } catch (error) {
      console.error('Failed to save case:', error);
    }
  };

  const handleNewCase = () => {
    setCaseData({
      conversation: [],
      evidence: [],
      evidenceChecklist: [],
    });
    setCurrentStep(1);
    setActiveTab('consult');
  };

  const handleLoadCase = (savedCase: CaseData) => {
    setCaseData(savedCase);
    if (savedCase.analysis) {
      setCurrentStep(3);
    } else if (savedCase.evidence.length > 0) {
      setCurrentStep(3);
    } else if (savedCase.conversation.length > 0) {
      setCurrentStep(2);
    } else {
      setCurrentStep(1);
    }
    setActiveTab('consult');
  };

  const handleDeleteCase = async (caseId: string) => {
    if (!confirm('确定要删除这个案件吗？此操作无法恢复。')) return;

    try {
      await deleteCase(caseId);
    } catch (error) {
      console.error('Failed to delete case:', error);
      alert('删除失败，请稍后重试');
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <AppHeader
        userName={user?.name}
        onLogout={logout}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        unreadMessagesCount={totalUnread}
        onNewCase={handleNewCase}
      />

      {activeTab === 'consult' ? (
        <>
          <div className="bg-white border-b border-gray-200">
            <div className="max-w-6xl w-full mx-auto px-4 py-4 md:px-6 md:py-6">
              <StepIndicator steps={STEPS} currentStep={currentStep} />
            </div>
          </div>

          <main className="max-w-6xl w-full mx-auto px-4 py-4 md:px-6 md:py-8 flex-1">
            {currentStep === 1 && (
              <ProblemDescription
                caseId={caseData.id}
                conversation={caseData.conversation}
                onUpdateConversation={conversation =>
                  updateCaseData({ conversation })
                }
                onCaseCreated={id => updateCaseData({ id })}
                onNext={handleNextStep}
              />
            )}
            {currentStep === 2 && (
              <EvidenceSubmission
                caseId={caseData.id}
                evidence={caseData.evidence}
                evidenceChecklist={caseData.evidenceChecklist || []}
                onUpdateEvidence={evidence => updateCaseData({ evidence })}
                onUpdateChecklist={evidenceChecklist =>
                  updateCaseData({ evidenceChecklist })
                }
                onNext={handleNextStep}
                onPrev={handlePrevStep}
              />
            )}
            {currentStep === 3 && (
              <CaseAnalysis
                caseData={caseData}
                onUpdateAnalysis={analysis =>
                  updateCaseData({ analysis, winRate: analysis.winRate })
                }
                onNext={handleNextStep}
                onPrev={handlePrevStep}
              />
            )}
            {currentStep === 4 && (
              <LawyerRecommendation
                caseData={caseData}
                onPrev={handlePrevStep}
                onNewCase={handleNewCase}
              />
            )}
          </main>
        </>
      ) : (
        <main className="max-w-6xl mx-auto px-6 py-8 flex-1 w-full">
          <UserProfile
            activeTab={
              activeTab as 'cases' | 'points' | 'messages' | 'progress'
            }
            onLoadCase={handleLoadCase}
            onDeleteCase={handleDeleteCase}
            onUpdateStatus={updateCaseStatus}
            cases={cases}
            isLoading={isLoading}
            conversations={conversations}
            totalUnread={totalUnread}
            convLoading={convLoading}
            onNewCase={handleNewCase}
          />
        </main>
      )}
    </div>
  );
}

import { useState } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { useCases } from '../../hooks/useCases';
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
    const { user, logout } = useAuth();
    const { cases, saveCase, deleteCase, updateCaseStatus, isLoading } = useCases();
    const [currentStep, setCurrentStep] = useState(1);
    const [showProfile, setShowProfile] = useState(false);
    const [caseData, setCaseData] = useState<CaseData>({
        conversation: [],
        evidence: [],
        evidenceChecklist: [],
    });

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
        setShowProfile(false);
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
        setShowProfile(false);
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

    if (showProfile) {
        return (
            <div className="min-h-screen bg-gray-50">
                <AppHeader
                    showBackButton
                    onBackToConsult={() => setShowProfile(false)}
                />
                <main className="max-w-6xl mx-auto px-6 py-8">
                    <UserProfile
                        onLoadCase={handleLoadCase}
                        onNewCase={handleNewCase}
                        onDeleteCase={handleDeleteCase}
                        onUpdateStatus={updateCaseStatus}
                        cases={cases}
                        isLoading={isLoading}
                    />
                </main>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50">
            <AppHeader
                userName={user?.name}
                onShowProfile={() => setShowProfile(true)}
                onLogout={logout}
            />

            <div className="bg-white border-b border-gray-200">
                <div className="max-w-6xl mx-auto px-4 py-4 md:px-6 md:py-6">
                    <StepIndicator steps={STEPS} currentStep={currentStep} />
                </div>
            </div>

            <main className="max-w-6xl mx-auto px-4 py-4 md:px-6 md:py-8">
                {currentStep === 1 && (
                    <ProblemDescription
                        caseId={caseData.id}
                        conversation={caseData.conversation}
                        onUpdateConversation={(conversation) =>
                            updateCaseData({ conversation })
                        }
                        onCaseCreated={(id) => updateCaseData({ id })}
                        onNext={handleNextStep}
                    />
                )}
                {currentStep === 2 && (
                    <EvidenceSubmission
                        caseId={caseData.id}
                        evidence={caseData.evidence}
                        evidenceChecklist={caseData.evidenceChecklist || []}
                        onUpdateEvidence={(evidence) => updateCaseData({ evidence })}
                        onUpdateChecklist={(evidenceChecklist) => updateCaseData({ evidenceChecklist })}
                        onNext={handleNextStep}
                        onPrev={handlePrevStep}
                    />
                )}
                {currentStep === 3 && (
                    <CaseAnalysis
                        caseData={caseData}
                        onUpdateAnalysis={(analysis) => updateCaseData({ analysis, winRate: analysis.winRate })}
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
        </div>
    );
}

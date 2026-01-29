import { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { LawyerAuthProvider, useLawyerAuth } from './contexts/LawyerAuthContext';
import { AdminAuthProvider, useAdminAuth } from './contexts/AdminAuthContext';
import { AuthPage } from './components/AuthPage';
import { LawyerAuthPage } from './components/LawyerAuthPage';
import { AdminAuthPage } from './components/AdminAuthPage';
import { LawyerDashboard } from './components/LawyerDashboard';
import { AdminDashboard } from './components/AdminDashboard';
import { StepIndicator } from './components/StepIndicator';
import { ProblemDescription } from './components/ProblemDescription';
import { EvidenceSubmission } from './components/EvidenceSubmission';
import { CaseAnalysis } from './components/CaseAnalysis';
import { LawyerRecommendation } from './components/LawyerRecommendation';
import { UserProfile } from './components/UserProfile';
import { EmailVerificationModal } from './components/EmailVerificationModal';
import { useCases } from './hooks/useCases';
import { Scale, User, LogOut, History, Briefcase, Shield } from 'lucide-react';
import { toast } from 'sonner';

interface CaseData {
  id?: string;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: Array<{ id: string; name: string; type: string; file?: File }>;
  analysis?: {
    winRate: number;
    summary: string;
    verdict: string;
  };
  createdAt?: string;
  updatedAt?: string;
  status?: 'draft' | 'completed';
}

function MainApp() {
  const { user, logout } = useAuth();
  const { cases, saveCase, deleteCase, fetchCases } = useCases();
  const [currentStep, setCurrentStep] = useState(1);
  const [showProfile, setShowProfile] = useState(false);
  const [caseData, setCaseData] = useState<CaseData>({
    conversation: [],
    evidence: [],
  });
  const [isSaving, setIsSaving] = useState(false);

  const steps = [
    { number: 1, title: '描述问题' },
    { number: 2, title: '提交证据' },
    { number: 3, title: '分析案情' },
    { number: 4, title: '推荐律师' },
  ];

  const handleNextStep = async () => {
    if (currentStep < 4) {
      setCurrentStep(currentStep + 1);
      await saveCaseToCloud();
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

    setIsSaving(true);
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
    } finally {
      setIsSaving(false);
    }
  };

  const handleNewCase = () => {
    setCaseData({
      conversation: [],
      evidence: [],
    });
    setCurrentStep(1);
    setShowProfile(false);
  };

  const handleLoadCase = (savedCase: CaseData) => {
    setCaseData(savedCase);
    if (savedCase.analysis) {
      setCurrentStep(4);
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
        <header className="bg-white border-b border-gray-200">
          <div className="max-w-6xl mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                  <Scale className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h1 className="font-semibold text-gray-900">AI法律助手</h1>
                  <p className="text-sm text-gray-500">智能法律咨询服务</p>
                </div>
              </div>
              <button
                onClick={() => setShowProfile(false)}
                className="px-4 py-2 text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                返回咨询
              </button>
            </div>
          </div>
        </header>

        <main className="max-w-6xl mx-auto px-6 py-8">
          <UserProfile
            onLoadCase={handleLoadCase}
            onNewCase={handleNewCase}
            onDeleteCase={handleDeleteCase}
            cases={cases}
          />
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <Scale className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="font-semibold text-gray-900">AI法律助手</h1>
                <p className="text-sm text-gray-500">智能法律咨询服务</p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={() => setShowProfile(true)}
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <History className="w-4 h-4" />
                我的案件
              </button>
              <div className="flex items-center gap-2 px-3 py-2 bg-gray-100 rounded-lg">
                <User className="w-4 h-4 text-gray-600" />
                <span className="text-sm text-gray-700">{user?.name}</span>
              </div>
              <button
                onClick={logout}
                className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                title="退出登录"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="bg-white border-b border-gray-200">
        <div className="max-w-6xl mx-auto px-6 py-6">
          <StepIndicator steps={steps} currentStep={currentStep} />
        </div>
      </div>

      <main className="max-w-6xl mx-auto px-6 py-8">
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
            onNewCase={handleNewCase}
          />
        )}
      </main>
    </div>
  );
}

function AppWithAuth() {
  const { user, isLoading, login, register, requestCode, verifyCode } = useAuth();
  const [error, setError] = useState('');
  const [isLawyerMode, setIsLawyerMode] = useState(false);
  const [verificationNeeded, setVerificationNeeded] = useState<{email: string, role: 'user' | 'lawyer'} | null>(null);

  const handleLogin = async (email: string, password: string) => {
    try {
      setError('');
      await login(email, password);
    } catch (err: any) {
      if (err.message === '请先验证邮箱') {
        setVerificationNeeded({ email, role: 'user' });
      } else {
        setError(err instanceof Error ? err.message : '登录失败');
      }
    }
  };

  const handleRegister = async (name: string, email: string, password: string, invitationCode?: string) => {
    try {
      setError('');
      await register(name, email, password, invitationCode);
      // After registration, show verification modal
      setVerificationNeeded({ email, role: 'user' });
      toast.success("注册成功，请验证邮箱");
    } catch (err) {
      setError(err instanceof Error ? err.message : '注册失败');
    }
  };

  const handleVerify = async (code: string) => {
    if (!verificationNeeded) return;
    await verifyCode(verificationNeeded.email, verificationNeeded.role, code);
    setVerificationNeeded(null);
    // After verification, user needs to login
    toast.info("验证成功，请登录");
  };

  const handleRequestCode = async (email: string, role: string, captchaToken: string) => {
    await requestCode(email, role, captchaToken);
  };

  const handleSwitchToLawyer = () => {
    setIsLawyerMode(true);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Scale className="w-12 h-12 text-blue-600 animate-pulse mx-auto mb-4" />
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <>
        <AuthPage onLogin={handleLogin} onRegister={handleRegister} />
        {error && (
          <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-50">
            {error}
          </div>
        )}
        {verificationNeeded && (
          <EmailVerificationModal
            isOpen={!!verificationNeeded}
            onClose={() => setVerificationNeeded(null)}
            email={verificationNeeded.email}
            role={verificationNeeded.role}
            onVerify={handleVerify}
            onRequestCode={handleRequestCode}
          />
        )}
        {/* Lawyer Entry Button */}
        <button
          onClick={handleSwitchToLawyer}
          className="fixed bottom-8 right-8 bg-indigo-600 text-white px-6 py-3 rounded-full shadow-lg hover:bg-indigo-700 transition-all flex items-center gap-2 hover:scale-105"
        >
          <Briefcase className="w-5 h-5" />
          我是律师
        </button>
      </>
    );
  }

  return <MainApp />;
}

function LawyerAppWithAuth() {
  const { lawyer, isLoading, login, register, requestCode, verifyCode } = useLawyerAuth();
  const [error, setError] = useState('');
  const [verificationNeeded, setVerificationNeeded] = useState<{email: string, role: 'user' | 'lawyer'} | null>(null);

  const handleLogin = async (email: string, password: string) => {
    try {
      setError('');
      await login(email, password);
    } catch (err: any) {
      if (err.message === '请先验证邮箱') {
        setVerificationNeeded({ email, role: 'lawyer' });
      } else {
        setError(err instanceof Error ? err.message : '登录失败');
      }
    }
  };

  const handleRegister = async (data: {
    name: string;
    email: string;
    password: string;
    lawFirm: string;
    licenseNumber: string;
    specialties: string[];
    phone: string;
  }, invitationCode?: string) => {
    try {
      setError('');
      await register(data, invitationCode);
      setVerificationNeeded({ email: data.email, role: 'lawyer' });
      toast.success("注册成功，请验证邮箱");
    } catch (err) {
      setError(err instanceof Error ? err.message : '注册失败');
    }
  };

  const handleVerify = async (code: string) => {
    if (!verificationNeeded) return;
    await verifyCode(verificationNeeded.email, verificationNeeded.role, code);
    setVerificationNeeded(null);
    toast.info("验证成功，请登录");
  };

  const handleRequestCode = async (email: string, role: string, captchaToken: string) => {
    await requestCode(email, role, captchaToken);
  };

  const handleBackToUser = () => {
    window.location.hash = '';
    window.location.reload();
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Briefcase className="w-12 h-12 text-indigo-600 animate-pulse mx-auto mb-4" />
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (!lawyer) {
    return (
      <>
        <LawyerAuthPage
          onLogin={handleLogin}
          onRegister={handleRegister}
          onBackToUser={handleBackToUser}
        />
        {error && (
          <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-50">
            {error}
          </div>
        )}
        {verificationNeeded && (
          <EmailVerificationModal
            isOpen={!!verificationNeeded}
            onClose={() => setVerificationNeeded(null)}
            email={verificationNeeded.email}
            role={verificationNeeded.role}
            onVerify={handleVerify}
            onRequestCode={handleRequestCode}
          />
        )}
      </>
    );
  }

  return <LawyerDashboard />;
}

function AdminAppWithAuth() {
  const { admin, isLoading, login } = useAdminAuth();
  const [error, setError] = useState('');

  const handleLogin = async (email: string, password: string) => {
    try {
      setError('');
      await login(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : '登录失败');
    }
  };

  const handleBackToUser = () => {
    window.location.hash = '';
    window.location.reload();
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center">
        <div className="text-center">
          <Shield className="w-12 h-12 text-purple-500 animate-pulse mx-auto mb-4" />
          <p className="text-gray-400">加载中...</p>
        </div>
      </div>
    );
  }

  if (!admin) {
    return (
      <>
        <AdminAuthPage onLogin={handleLogin} onBackToUser={handleBackToUser} />
        {error && (
          <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-50">
            {error}
          </div>
        )}
      </>
    );
  }

  return <AdminDashboard />;
}

export default function App() {
  const [mode, setMode] = useState<'user' | 'lawyer' | 'admin'>('user');

  // Check URL hash to determine mode
  useEffect(() => {
    if (window.location.hash === '#lawyer') {
      setMode('lawyer');
    } else if (window.location.hash === '#admin') {
      setMode('admin');
    }
  }, []);

  const handleSwitchToLawyer = () => {
    setMode('lawyer');
    window.location.hash = '#lawyer';
  };

  const handleSwitchToUser = () => {
    setMode('user');
    window.location.hash = '';
  };

  if (mode === 'admin') {
    return (
      <AdminAuthProvider>
        <AdminAppWithAuth />
      </AdminAuthProvider>
    );
  }

  if (mode === 'lawyer') {
    return (
      <LawyerAuthProvider>
        <LawyerAppWithAuth />
      </LawyerAuthProvider>
    );
  }

  return (
    <AuthProvider>
      <AppWrapper onSwitchToLawyer={handleSwitchToLawyer} />
    </AuthProvider>
  );
}

function AppWrapper({ onSwitchToLawyer }: { onSwitchToLawyer: () => void }) {
  const { user, isLoading, login, register, requestCode, verifyCode } = useAuth();
  const [error, setError] = useState('');
  const [verificationNeeded, setVerificationNeeded] = useState<{email: string, role: 'user' | 'lawyer'} | null>(null);

  const handleLogin = async (email: string, password: string) => {
    try {
      setError('');
      await login(email, password);
    } catch (err: any) {
      if (err.message === '请先验证邮箱') {
        setVerificationNeeded({ email, role: 'user' });
      } else {
        setError(err instanceof Error ? err.message : '登录失败');
      }
    }
  };

  const handleRegister = async (name: string, email: string, password: string, invitationCode?: string) => {
    try {
      setError('');
      await register(name, email, password, invitationCode);
      setVerificationNeeded({ email, role: 'user' });
      toast.success("注册成功，请验证邮箱");
    } catch (err) {
      setError(err instanceof Error ? err.message : '注册失败');
    }
  };

  const handleVerify = async (code: string) => {
    if (!verificationNeeded) return;
    await verifyCode(verificationNeeded.email, verificationNeeded.role, code);
    setVerificationNeeded(null);
    toast.info("验证成功，请登录");
  };

  const handleRequestCode = async (email: string, role: string, captchaToken: string) => {
    await requestCode(email, role, captchaToken);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Scale className="w-12 h-12 text-blue-600 animate-pulse mx-auto mb-4" />
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return (
      <>
        <AuthPage onLogin={handleLogin} onRegister={handleRegister} />
        {error && (
          <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-50">
            {error}
          </div>
        )}
        {verificationNeeded && (
          <EmailVerificationModal
            isOpen={!!verificationNeeded}
            onClose={() => setVerificationNeeded(null)}
            email={verificationNeeded.email}
            role={verificationNeeded.role}
            onVerify={handleVerify}
            onRequestCode={handleRequestCode}
          />
        )}
        {/* Lawyer Entry Button */}
        <button
          onClick={onSwitchToLawyer}
          className="fixed bottom-8 right-8 bg-indigo-600 text-white px-6 py-3 rounded-full shadow-lg hover:bg-indigo-700 transition-all flex items-center gap-2 hover:scale-105"
        >
          <Briefcase className="w-5 h-5" />
          我是律师
        </button>
      </>
    );
  }

  return <MainApp />;
}


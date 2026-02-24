import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { PointsProvider } from '../../contexts/PointsContext';
import { LandingPage } from '../landing/LandingPage';
import { AuthPage } from '../auth/AuthPage';
import { MainApp } from './MainApp';
import { EmailVerificationModal } from '../auth/EmailVerificationModal';
import { Briefcase } from 'lucide-react';
import logoImg from '../../assets/logo.png';
import { toast } from 'sonner';
import { FeedbackWidget } from '../../components/shared/FeedbackWidget';

export function UserAppWithAuth() {
  const { user, isLoading, login, register, requestCode, verifyCode } =
    useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  const [verificationNeeded, setVerificationNeeded] = useState<{
    email: string;
    role: 'user' | 'lawyer';
    autoSend?: boolean;
  } | null>(null);
  const [showAuth, setShowAuth] = useState(false);
  const [registrationComplete, setRegistrationComplete] = useState(false);

  const handleSwitchToLawyer = () => {
    navigate('/lawyer');
  };

  const handleLogin = async (email: string, password: string) => {
    try {
      setError('');
      await login(email, password);
    } catch (err: any) {
      if (err.message === '请先验证邮箱') {
        setVerificationNeeded({ email, role: 'user', autoSend: false });
      } else {
        setError(err instanceof Error ? err.message : '登录失败');
      }
    }
  };

  const handleRegister = async (
    name: string,
    email: string,
    password: string,
    invitationCode?: string,
  ) => {
    if (!register) return;
    try {
      setError('');
      await register({ name, email, password }, invitationCode);
      setRegistrationComplete(true);
      setVerificationNeeded({ email, role: 'user', autoSend: true });
      toast.success('注册成功，验证码已发送至您的邮箱');
    } catch (err) {
      setError(err instanceof Error ? err.message : '注册失败');
    }
  };

  const handleVerify = async (code: string) => {
    if (!verificationNeeded || !verifyCode) return;
    await verifyCode(verificationNeeded.email, verificationNeeded.role, code);
    setVerificationNeeded(null);
    setShowAuth(true);
    setRegistrationComplete(true);
    toast.success('邮箱验证成功，请登录');
  };

  const handleRequestCode = async (
    email: string,
    role: string,
    captchaToken: string,
  ) => {
    if (!requestCode) return;
    await requestCode(email, role, captchaToken);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <img
            src={logoImg}
            alt="AI法律助手"
            className="w-12 h-12 rounded-lg animate-pulse mx-auto mb-4"
          />
          <p className="text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  return (
    <>
      {!user ? (
        <div className="relative min-h-screen">
          {showAuth ? (
            <AuthPage
              onLogin={handleLogin}
              onRegister={handleRegister}
              forceLoginMode={registrationComplete}
            />
          ) : (
            <LandingPage
              onGetStarted={() => {
                setShowAuth(true);
                setRegistrationComplete(false);
              }}
            />
          )}
          {error && (
            <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-[60]">
              {error}
            </div>
          )}
          {/* Lawyer Entry Button */}
          {!showAuth && (
            <button
              onClick={handleSwitchToLawyer}
              className="fixed bottom-8 right-8 bg-indigo-600 text-white px-6 py-3 rounded-full shadow-lg hover:bg-indigo-700 transition-all flex items-center gap-2 hover:scale-105 z-40"
            >
              <Briefcase className="w-5 h-5" />
              我是律师
            </button>
          )}
        </div>
      ) : (
        <PointsProvider>
          <MainApp />
        </PointsProvider>
      )}

      {verificationNeeded && (
        <EmailVerificationModal
          isOpen={true}
          onClose={() => setVerificationNeeded(null)}
          email={verificationNeeded.email}
          role={verificationNeeded.role}
          onVerify={handleVerify}
          onRequestCode={handleRequestCode}
          initialAutoSend={verificationNeeded.autoSend}
        />
      )}
      {user && <FeedbackWidget variant="fab" userType="user" />}
    </>
  );
}

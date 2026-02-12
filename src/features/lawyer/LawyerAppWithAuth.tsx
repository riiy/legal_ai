import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useLawyerAuth } from '../../contexts/LawyerAuthContext';
import { PointsProvider } from '../../contexts/PointsContext';
import { LawyerAuthPage } from '../auth/LawyerAuthPage';
import { LawyerDashboard } from './LawyerDashboard';
import { EmailVerificationModal } from '../auth/EmailVerificationModal';
import { Briefcase } from 'lucide-react';
import { toast } from 'sonner';
import { FeedbackWidget } from '../../components/shared/FeedbackWidget';

export function LawyerAppWithAuth() {
    const { lawyer, isLoading, login, register, requestCode, verifyCode } = useLawyerAuth();
    const navigate = useNavigate();
    const [error, setError] = useState('');
    const [verificationNeeded, setVerificationNeeded] = useState<{ email: string, role: 'user' | 'lawyer' } | null>(null);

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
        try {
            await verifyCode(verificationNeeded.email, verificationNeeded.role, code);
            setVerificationNeeded(null);
            toast.info("验证成功，请登录");
        } catch (err: any) {
            toast.error(err.message || "验证失败");
        }
    };

    const handleRequestCode = async (email: string, role: string, captchaToken: string) => {
        await requestCode(email, role, captchaToken);
    };

    const handleBackToUser = () => {
        navigate('/');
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

    return (
        <>
            {!lawyer ? (
                <div className="relative min-h-screen">
                    <LawyerAuthPage
                        onLogin={handleLogin}
                        onRegister={handleRegister}
                        onBackToUser={handleBackToUser}
                    />
                    {error && (
                        <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-[60]">
                            {error}
                        </div>
                    )}
                </div>
            ) : (
                <PointsProvider>
                    <LawyerDashboard />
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
                />
            )}
            {lawyer && <FeedbackWidget variant="fab" userType="lawyer" />}
        </>
    );
}

import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import {
  InputOTP,
  InputOTPGroup,
  InputOTPSlot,
} from '../../components/ui/input-otp';
import { Button } from '../../components/ui/button';
import { Mail, RefreshCcw, ShieldCheck, ShieldAlert, X } from 'lucide-react';
import { toast } from 'sonner';

interface EmailVerificationModalProps {
  isOpen: boolean;
  onClose: () => void;
  email: string;
  role: 'user' | 'lawyer';
  onVerify: (code: string) => Promise<void>;
  onRequestCode: (
    email: string,
    role: string,
    captchaToken: string,
  ) => Promise<void>;
  initialAutoSend?: boolean;
}

export function EmailVerificationModal({
  isOpen,
  onClose,
  email,
  role,
  onVerify,
  onRequestCode,
  initialAutoSend = false,
}: EmailVerificationModalProps) {
  const [code, setCode] = useState('');
  const [isVerifying, setIsVerifying] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [countdown, setCountdown] = useState(initialAutoSend ? 60 : 0);
  const [captchaToken, setCaptchaToken] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // If initialAutoSend is true, we assume code was just sent.
  // We can also set a message or toast to inform the user.
  useEffect(() => {
    if (initialAutoSend && isOpen) {
      // Optional: toast.success('验证码已自动发送至您的邮箱');
    }
  }, [initialAutoSend, isOpen]);

  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (countdown > 0) {
      timer = setTimeout(() => setCountdown(countdown - 1), 1000);
    }
    return () => clearTimeout(timer);
  }, [countdown]);

  if (!isOpen) return null;

  const handleSendCode = async () => {
    if (countdown > 0 || isSending) return;

    if (!captchaToken) {
      toast.info('请先完成人机验证');
      return;
    }

    setIsSending(true);
    setError(null);
    try {
      await onRequestCode(email, role, captchaToken);
      setCountdown(60);
      toast.success('验证码已发送至您的邮箱');
    } catch (error: any) {
      toast.error(error.message || '发送验证码失败，请重试');
      setError(error.message || '发送验证码失败，请重试');
    } finally {
      setIsSending(false);
      setCaptchaToken(null);
    }
  };

  const handleVerify = async () => {
    if (code.length !== 6 || isVerifying) return;

    setIsVerifying(true);
    setError(null);
    try {
      await onVerify(code);
      toast.success('验证成功');
      onClose();
    } catch (error: any) {
      const errorMsg = error.message || '验证失败，请检查验证码';
      toast.error(errorMsg);
      setError(errorMsg);
      // Optional: clear code on error if you want user to re-type
      if (errorMsg === '验证码错误') {
        setCode('');
      }
    } finally {
      setIsVerifying(false);
    }
  };

  return createPortal(
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 10000,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: 'rgba(0, 0, 0, 0.65)',
        backdropFilter: 'blur(4px)',
        padding: '1rem',
      }}
    >
      <div
        style={{
          backgroundColor: 'white',
          width: '100%',
          maxWidth: '460px',
          borderRadius: '1.5rem',
          boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
          overflow: 'hidden',
          position: 'relative',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <button
          onClick={onClose}
          style={{
            position: 'absolute',
            right: '1rem',
            top: '1rem',
            padding: '0.25rem',
            borderRadius: '9999px',
            border: 'none',
            background: 'none',
            cursor: 'pointer',
            color: '#9ca3af',
            zIndex: 10,
          }}
        >
          <X className="h-5 w-5" />
        </button>

        <div className="p-8">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-blue-100 mb-6">
            <Mail className="h-7 w-7 text-blue-600" />
          </div>

          <h2 className="text-center text-2xl font-bold text-gray-900 mb-2">
            验证您的邮箱
          </h2>
          <p className="text-center text-gray-500 mb-8">
            我们已向{' '}
            <span className="font-semibold text-gray-900">{email}</span>{' '}
            发送了6位验证码。
          </p>

          <div className="flex flex-col items-center justify-center space-y-8">
            {/* Simulated CAPTCHA Widget */}
            {!captchaToken && countdown === 0 && (
              <div
                onClick={() => setCaptchaToken('test-token')}
                className="w-full max-w-[320px] p-5 border-2 border-dashed border-blue-200 rounded-xl bg-blue-50/30 hover:bg-blue-50/60 cursor-pointer flex items-center gap-4 transition-all"
              >
                <div className="h-6 w-6 rounded border-2 border-blue-400 flex-shrink-0 bg-white" />
                <span className="text-sm text-blue-700 font-medium flex-grow">
                  点击进行人机验证
                </span>
                <ShieldAlert className="h-5 w-5 text-blue-400" />
              </div>
            )}

            {captchaToken && countdown === 0 && (
              <div className="flex items-center gap-2 text-sm font-medium text-green-600 bg-green-50 px-6 py-3 rounded-full border border-green-100">
                <ShieldCheck className="h-5 w-5" />
                <span>人机验证已通过</span>
              </div>
            )}

            <div
              style={{
                width: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '12px',
              }}
              className={`transition-all duration-300 ${countdown > 0 || captchaToken ? 'opacity-100 transform scale-100' : 'opacity-20 transform scale-95 pointer-events-none'}`}
            >
              <InputOTP
                maxLength={6}
                value={code}
                onChange={value => {
                  setCode(value);
                  if (error) setError(null);
                }}
                disabled={isVerifying}
              >
                <InputOTPGroup style={{ gap: '10px' }}>
                  {[0, 1, 2, 3, 4, 5].map(index => (
                    <InputOTPSlot
                      key={index}
                      index={index}
                      style={{
                        width: '54px',
                        height: '64px',
                        fontSize: '24px',
                        fontWeight: '600',
                        borderRadius: '12px',
                        border: `2px solid ${error ? '#ef4444' : '#e5e7eb'}`,
                        backgroundColor: error ? '#fef2f2' : '#f9fafb',
                      }}
                    />
                  ))}
                </InputOTPGroup>
              </InputOTP>

              {error && (
                <div className="flex items-center gap-2 text-sm font-medium text-red-600 bg-red-50 px-4 py-2 rounded-lg border border-red-100 animate-in fade-in slide-in-from-top-2 duration-300">
                  <ShieldAlert className="h-4 w-4" />
                  <span>{error}</span>
                </div>
              )}
            </div>

            <div className="text-sm text-center">
              {countdown > 0 ? (
                <p className="text-gray-500 font-medium">
                  收不到验证码？可在{' '}
                  <span className="text-blue-600">{countdown}s</span> 后重发
                </p>
              ) : (
                <button
                  type="button"
                  onClick={handleSendCode}
                  disabled={isSending}
                  className={`font-semibold inline-flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${
                    isSending
                      ? 'text-gray-300 cursor-not-allowed'
                      : 'text-blue-600 hover:bg-blue-50'
                  }`}
                >
                  {isSending ? (
                    <RefreshCcw className="h-4 w-4 animate-spin" />
                  ) : (
                    <RefreshCcw className="h-4 w-4" />
                  )}
                  发送/重新发送验证码
                </button>
              )}
            </div>
          </div>

          <div className="mt-10">
            <Button
              type="button"
              className="w-full h-12 text-base font-bold bg-blue-600 hover:bg-blue-700 shadow-lg shadow-blue-600/20 rounded-xl"
              disabled={code.length !== 6 || isVerifying}
              onClick={handleVerify}
            >
              {isVerifying ? (
                <>
                  <RefreshCcw className="mr-2 h-5 w-5 animate-spin" />
                  验证中...
                </>
              ) : (
                '提交验证'
              )}
            </Button>
          </div>

          <div className="mt-6 flex items-center justify-center gap-2 text-[11px] text-gray-400 uppercase tracking-wider font-semibold">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Secure Verification</span>
          </div>
        </div>
      </div>
    </div>,
    document.body,
  );
}

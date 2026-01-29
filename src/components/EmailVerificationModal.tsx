import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "./ui/dialog";
import {
  InputOTP,
  InputOTPGroup,
  InputOTPSlot,
} from "./ui/input-otp";
import { Button } from "./ui/button";
import { Mail, RefreshCcw, ShieldCheck, ShieldAlert } from "lucide-react";
import { toast } from "sonner";

interface EmailVerificationModalProps {
  isOpen: boolean;
  onClose: () => void;
  email: string;
  role: 'user' | 'lawyer';
  onVerify: (code: string) => Promise<void>;
  onRequestCode: (email: string, role: string, captchaToken: string) => Promise<void>;
}

export function EmailVerificationModal({
  isOpen,
  onClose,
  email,
  role,
  onVerify,
  onRequestCode,
}: EmailVerificationModalProps) {
  const [code, setCode] = useState("");
  const [isVerifying, setIsVerifying] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [captchaToken, setCaptchaToken] = useState<string | null>(null);

  useEffect(() => {
    let timer: NodeJS.Timeout;
    if (countdown > 0) {
      timer = setTimeout(() => setCountdown(countdown - 1), 1000);
    }
    return () => clearTimeout(timer);
  }, [countdown]);

  const handleSendCode = async () => {
    if (countdown > 0 || isSending) return;
    
    // In a real implementation, the user would click a CAPTCHA widget here.
    // For this prototype, we simulate a CAPTCHA challenge.
    if (!captchaToken) {
      toast.info("请先完成人机验证");
      return;
    }

    setIsSending(true);
    try {
      await onRequestCode(email, role, captchaToken);
      setCountdown(60);
      toast.success("验证码已发送至您的邮箱");
    } catch (error: any) {
      toast.error(error.message || "发送验证码失败，请重试");
    } finally {
      setIsSending(false);
    }
  };

  const handleVerify = async () => {
    if (code.length !== 6 || isVerifying) return;

    setIsVerifying(true);
    try {
      await onVerify(code);
      toast.success("验证成功");
      onClose();
    } catch (error: any) {
      toast.error(error.message || "验证失败，请检查验证码");
    } finally {
      setIsVerifying(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-blue-100 mb-4">
            <Mail className="h-6 w-6 text-blue-600" />
          </div>
          <DialogTitle className="text-center text-xl">验证您的邮箱</DialogTitle>
          <DialogDescription className="text-center pt-2">
            我们已向 <span className="font-medium text-gray-900">{email}</span> 发送了6位验证码。
          </DialogDescription>
        </DialogHeader>

        <div className="flex flex-col items-center justify-center space-y-6 py-4">
          {/* Simulated CAPTCHA Widget */}
          {!captchaToken && countdown === 0 && (
            <div 
              onClick={() => setCaptchaToken("test-token")}
              className="w-full max-w-[300px] p-4 border rounded-lg bg-gray-50 hover:bg-gray-100 cursor-pointer flex items-center gap-3 transition-colors border-dashed border-blue-300"
            >
              <div className="h-6 w-6 rounded border-2 border-blue-400 flex-shrink-0" />
              <span className="text-sm text-gray-600 flex-grow">点击进行人机验证</span>
              <ShieldAlert className="h-5 w-5 text-blue-400" />
            </div>
          )}

          {captchaToken && countdown === 0 && (
            <div className="flex items-center gap-2 text-sm text-green-600 bg-green-50 px-4 py-2 rounded-full border border-green-100">
              <ShieldCheck className="h-4 w-4" />
              <span>人机验证已通过</span>
            </div>
          )}

          <div className={`transition-opacity duration-300 ${countdown > 0 || captchaToken ? 'opacity-100' : 'opacity-30 pointer-events-none'}`}>
            <InputOTP
              maxLength={6}
              value={code}
              onChange={(value) => setCode(value)}
              disabled={isVerifying}
            >
              <InputOTPGroup>
                <InputOTPSlot index={0} />
                <InputOTPSlot index={1} />
                <InputOTPSlot index={2} />
                <InputOTPSlot index={3} />
                <InputOTPSlot index={4} />
                <InputOTPSlot index={5} />
              </InputOTPGroup>
            </InputOTP>
          </div>

          <div className="text-sm text-center">
            {countdown > 0 ? (
              <p className="text-gray-500">
                收不到验证码？可在 <span className="font-medium text-blue-600">{countdown}s</span> 后重发
              </p>
            ) : (
              <button
                type="button"
                onClick={handleSendCode}
                disabled={isSending || !captchaToken}
                className={`font-medium inline-flex items-center gap-1 ${
                  isSending || !captchaToken ? 'text-gray-400 cursor-not-allowed' : 'text-blue-600 hover:text-blue-700'
                }`}
              >
                {isSending ? (
                  <RefreshCcw className="h-3 w-3 animate-spin" />
                ) : (
                  <RefreshCcw className="h-3 w-3" />
                )}
                发送/重新发送验证码
              </button>
            )}
          </div>
        </div>

        <DialogFooter className="sm:justify-center">
          <Button
            type="button"
            className="w-full sm:w-auto min-w-[120px] bg-blue-600 hover:bg-blue-700"
            disabled={code.length !== 6 || isVerifying}
            onClick={handleVerify}
          >
            {isVerifying ? (
              <>
                <RefreshCcw className="mr-2 h-4 w-4 animate-spin" />
                验证中...
              </>
            ) : (
              "提交验证"
            )}
          </Button>
        </DialogFooter>

        <div className="mt-4 flex items-center justify-center gap-1 text-[10px] text-gray-400">
          <ShieldCheck className="h-3 w-3" />
          <span>您的账户安全受到保护</span>
        </div>
      </DialogContent>
    </Dialog>
  );
}

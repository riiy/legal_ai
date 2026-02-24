import { useState, useEffect } from 'react';
import {
  Mail,
  Lock,
  User,
  Eye,
  EyeOff,
  Shield,
  Briefcase,
  CreditCard,
  Building2,
} from 'lucide-react';
import { CaseTagSelect } from '../user/CaseTagSelect';

interface LawyerAuthPageProps {
  onLogin: (email: string, password: string) => void;
  onRegister: (
    data: {
      name: string;
      email: string;
      password: string;
      lawFirm: string;
      licenseNumber: string;
      specialties: string[];
      phone: string;
    },
    invitationCode?: string,
  ) => void;
  onBackToUser: () => void;
  forceLoginMode?: boolean;
}

export function LawyerAuthPage({
  onLogin,
  onRegister,
  onBackToUser,
  forceLoginMode,
}: LawyerAuthPageProps) {
  const [isLogin, setIsLogin] = useState(true);
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    lawFirm: '',
    licenseNumber: '',
    phone: '',
    invitationCode: '',
  });
  const [selectedSpecialties, setSelectedSpecialties] = useState<string[]>([]);
  const [showPassword, setShowPassword] = useState(false);
  const [errors, setErrors] = useState<{ [key: string]: string }>({});

  useEffect(() => {
    // Check for invitation code in URL
    const params = new URLSearchParams(window.location.search);
    const code = params.get('invitation_code');
    if (code) {
      setFormData(prev => ({ ...prev, invitationCode: code }));
      setIsLogin(false); // Switch to register mode
    }
  }, []);

  useEffect(() => {
    if (forceLoginMode) {
      setIsLogin(true);
      setStep(1);
      setErrors({});
    }
  }, [forceLoginMode]);

  const validateEmail = (email: string) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  };

  const validatePhone = (phone: string) => {
    const re = /^1[3-9]\d{9}$/;
    return re.test(phone);
  };

  const validateLicenseNumber = (license: string) => {
    // 律师证号通常是14位数字
    const re = /^\d{14}$/;
    return re.test(license);
  };

  const validateStep1 = () => {
    const newErrors: { [key: string]: string } = {};

    if (!formData.email.trim()) {
      newErrors.email = '请输入邮箱';
    } else if (!validateEmail(formData.email)) {
      newErrors.email = '请输入有效的邮箱地址';
    }

    if (!formData.password) {
      newErrors.password = '请输入密码';
    } else if (formData.password.length < 6) {
      newErrors.password = '密码至少需要6位';
    }

    if (!isLogin) {
      if (!formData.confirmPassword) {
        newErrors.confirmPassword = '请确认密码';
      } else if (formData.password !== formData.confirmPassword) {
        newErrors.confirmPassword = '两次密码输入不一致';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const validateStep2 = () => {
    const newErrors: { [key: string]: string } = {};

    if (
      formData.licenseNumber.trim() &&
      !validateLicenseNumber(formData.licenseNumber)
    ) {
      newErrors.licenseNumber = '律师证号格式不正确（应为14位数字）';
    }

    if (formData.phone.trim() && !validatePhone(formData.phone)) {
      newErrors.phone = '请输入有效的手机号';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (isLogin) {
      if (validateStep1()) {
        onLogin(formData.email, formData.password);
      }
      return;
    }

    // Register Box
    if (step === 1) {
      if (validateStep1()) {
        setStep(2);
      }
    } else {
      if (validateStep2()) {
        onRegister(
          {
            name: formData.name,
            email: formData.email,
            password: formData.password,
            lawFirm: formData.lawFirm,
            licenseNumber: formData.licenseNumber,
            specialties: selectedSpecialties,
            phone: formData.phone,
          },
          formData.invitationCode,
        );
      }
    }
  };

  const handleSwitchMode = () => {
    setIsLogin(!isLogin);
    setStep(1); // Reset step when switching mode
    setErrors({});
    // 保留 invitationCode，只重置其他字段
    setFormData(prev => ({
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
      lawFirm: '',
      licenseNumber: '',
      phone: '',
      invitationCode: prev.invitationCode, // 保留邀请码
    }));
    setSelectedSpecialties([]);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-indigo-50 flex items-center justify-center p-6">
      <div className="w-full max-w-2xl">
        {/* Logo and Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-indigo-600 rounded-2xl mb-4 shadow-lg">
            <Briefcase className="w-8 h-8 text-white" />
          </div>
          <h1 className="font-bold text-gray-900 mb-2">律师服务平台</h1>
          <p className="text-gray-600">专业、可信赖的法律服务</p>
        </div>

        {/* Auth Card */}
        <div className="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
          {/* Tabs */}
          <div className="flex border-b border-gray-200">
            <button
              onClick={() => handleSwitchMode()}
              className={`flex-1 py-4 text-center font-medium transition-colors ${
                isLogin
                  ? 'text-indigo-600 border-b-2 border-indigo-600 bg-indigo-50'
                  : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
              }`}
            >
              律师登录
            </button>
            <button
              onClick={() => handleSwitchMode()}
              className={`flex-1 py-4 text-center font-medium transition-colors ${
                !isLogin
                  ? 'text-indigo-600 border-b-2 border-indigo-600 bg-indigo-50'
                  : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
              }`}
            >
              律师注册
            </button>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="p-8">
            <div className="space-y-5 max-h-[60vh] overflow-y-auto pr-2">
              {/* Step 2: Lawyer Info */}
              {!isLogin && step === 2 && (
                <>
                  <div className="mb-4 p-3 bg-blue-50 text-blue-700 rounded-lg text-sm flex items-start gap-2">
                    <Shield className="w-5 h-5 flex-shrink-0 mt-0.5" />
                    <p>以下信息选填，完善信息有助于通过认证并获得更多案源。</p>
                  </div>

                  {/* Name */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      律师姓名{' '}
                      <span className="text-gray-400 text-xs font-normal">
                        (选填)
                      </span>
                    </label>
                    <div className="relative">
                      <User className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.name}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            name: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.name ? 'border-red-300' : 'border-gray-300'
                        }`}
                        placeholder="请输入真实姓名"
                      />
                    </div>
                  </div>

                  {/* Law Firm */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      所在律所{' '}
                      <span className="text-gray-400 text-xs font-normal">
                        (选填)
                      </span>
                    </label>
                    <div className="relative">
                      <Building2 className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.lawFirm}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            lawFirm: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.lawFirm ? 'border-red-300' : 'border-gray-300'
                        }`}
                        placeholder="例如：北京市某某律师事务所"
                      />
                    </div>
                  </div>

                  {/* License Number */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      律师证号{' '}
                      <span className="text-gray-400 text-xs font-normal">
                        (选填)
                      </span>
                    </label>
                    <div className="relative">
                      <CreditCard className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.licenseNumber}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            licenseNumber: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.licenseNumber
                            ? 'border-red-300'
                            : 'border-gray-300'
                        }`}
                        placeholder="14位律师证号"
                        maxLength={14}
                      />
                    </div>
                    {errors.licenseNumber && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.licenseNumber}
                      </p>
                    )}
                  </div>

                  {/* Phone */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      联系电话{' '}
                      <span className="text-gray-400 text-xs font-normal">
                        (选填)
                      </span>
                    </label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="tel"
                        value={formData.phone}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            phone: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.phone ? 'border-red-300' : 'border-gray-300'
                        }`}
                        placeholder="请输入手机号"
                        maxLength={11}
                      />
                    </div>
                    {errors.phone && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.phone}
                      </p>
                    )}
                  </div>

                  {/* Specialties */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      专业领域{' '}
                      <span className="text-gray-400 text-xs font-normal">
                        (选填)
                      </span>
                    </label>
                    <CaseTagSelect
                      value={selectedSpecialties}
                      onChange={setSelectedSpecialties}
                    />
                  </div>
                </>
              )}

              {/* Step 1 or Login: Email/Password */}
              {(isLogin || step === 1) && (
                <>
                  {/* Email */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      邮箱 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="email"
                        value={formData.email}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            email: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.email ? 'border-red-300' : 'border-gray-300'
                        }`}
                        placeholder="your@email.com"
                      />
                    </div>
                    {errors.email && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.email}
                      </p>
                    )}
                  </div>

                  {/* Password */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      密码 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type={showPassword ? 'text' : 'password'}
                        value={formData.password}
                        onChange={e =>
                          setFormData(prev => ({
                            ...prev,
                            password: e.target.value,
                          }))
                        }
                        className={`w-full pl-11 pr-11 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                          errors.password ? 'border-red-300' : 'border-gray-300'
                        }`}
                        placeholder="至少6位密码"
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                      >
                        {showPassword ? (
                          <EyeOff className="w-5 h-5" />
                        ) : (
                          <Eye className="w-5 h-5" />
                        )}
                      </button>
                    </div>
                    {errors.password && (
                      <p className="mt-1 text-sm text-red-600">
                        {errors.password}
                      </p>
                    )}
                  </div>

                  {!isLogin && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        确认密码 <span className="text-red-500">*</span>
                      </label>
                      <div className="relative">
                        <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                        <input
                          type={showPassword ? 'text' : 'password'}
                          value={formData.confirmPassword}
                          onChange={e =>
                            setFormData(prev => ({
                              ...prev,
                              confirmPassword: e.target.value,
                            }))
                          }
                          className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${
                            errors.confirmPassword
                              ? 'border-red-300'
                              : 'border-gray-300'
                          }`}
                          placeholder="再次输入密码"
                        />
                      </div>
                      {errors.confirmPassword && (
                        <p className="mt-1 text-sm text-red-600">
                          {errors.confirmPassword}
                        </p>
                      )}
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Submit Button */}
            <div className="flex gap-4 mt-6">
              {!isLogin && step === 2 && (
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="w-1/3 bg-gray-100 text-gray-700 py-3 rounded-lg font-medium hover:bg-gray-200 transition-colors"
                >
                  上一步
                </button>
              )}
              <button
                type="submit"
                className={`flex-1 bg-indigo-600 text-white py-3 rounded-lg font-medium hover:bg-indigo-700 transition-colors shadow-lg shadow-indigo-600/30 w-full`}
              >
                {isLogin ? '登录' : step === 1 ? '下一步' : '注册'}
              </button>
            </div>
          </form>

          {/* Professional Notice */}
          <div className="px-8 pb-8 pt-4 border-t border-gray-100 bg-gray-50">
            <div className="flex items-start gap-2 text-xs text-gray-600">
              <Shield className="w-4 h-4 text-indigo-600 flex-shrink-0 mt-0.5" />
              <p>
                注册即表示您同意遵守律师职业道德和执业规范。我们将验证您的律师资质，确保为用户提供专业可靠的法律服务。
              </p>
            </div>
          </div>
        </div>

        {/* Back to User Login */}
        <div className="mt-6 text-center">
          <button
            onClick={onBackToUser}
            className="text-sm text-gray-600 hover:text-gray-900 underline"
          >
            ← 返回用户登录
          </button>
        </div>
      </div>
    </div>
  );
}

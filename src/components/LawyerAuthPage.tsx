import { useState, useEffect } from 'react';
import { Mail, Lock, User, Eye, EyeOff, Shield, Briefcase, CreditCard, Building2 } from 'lucide-react';

interface LawyerAuthPageProps {
  onLogin: (email: string, password: string) => void;
  onRegister: (data: {
    name: string;
    email: string;
    password: string;
    lawFirm: string;
    licenseNumber: string;
    specialties: string[];
    phone: string;
  }, invitationCode?: string) => void;
  onBackToUser: () => void;
}

const SPECIALTIES = [
  '民事诉讼',
  '刑事辩护',
  '劳动纠纷',
  '婚姻家庭',
  '合同纠纷',
  '房产纠纷',
  '交通事故',
  '知识产权',
  '公司法务',
  '行政诉讼',
];

export function LawyerAuthPage({ onLogin, onRegister, onBackToUser }: LawyerAuthPageProps) {
  const [isLogin, setIsLogin] = useState(true);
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

  const validateForm = () => {
    const newErrors: { [key: string]: string } = {};

    if (!isLogin) {
      if (!formData.name.trim()) {
        newErrors.name = '请输入姓名';
      }

      if (!formData.lawFirm.trim()) {
        newErrors.lawFirm = '请输入律所名称';
      }

      if (!formData.licenseNumber.trim()) {
        newErrors.licenseNumber = '请输入律师证号';
      } else if (!validateLicenseNumber(formData.licenseNumber)) {
        newErrors.licenseNumber = '律师证号格式不正确（应为14位数字）';
      }

      if (!formData.phone.trim()) {
        newErrors.phone = '请输入手机号';
      } else if (!validatePhone(formData.phone)) {
        newErrors.phone = '请输入有效的手机号';
      }

      if (selectedSpecialties.length === 0) {
        newErrors.specialties = '请至少选择一个专业领域';
      }
    }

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

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    if (isLogin) {
      onLogin(formData.email, formData.password);
    } else {
      onRegister({
        name: formData.name,
        email: formData.email,
        password: formData.password,
        lawFirm: formData.lawFirm,
        licenseNumber: formData.licenseNumber,
        specialties: selectedSpecialties,
        phone: formData.phone,
      }, formData.invitationCode);
    }
  };

  const handleSwitchMode = () => {
    setIsLogin(!isLogin);
    setErrors({});
    setFormData({
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
      lawFirm: '',
      licenseNumber: '',
      phone: '',
      invitationCode: '',
    });
    setSelectedSpecialties([]);
  };

  const toggleSpecialty = (specialty: string) => {
    setSelectedSpecialties(prev =>
      prev.includes(specialty)
        ? prev.filter(s => s !== specialty)
        : [...prev, specialty]
    );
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
              className={`flex-1 py-4 text-center font-medium transition-colors ${isLogin
                ? 'text-indigo-600 border-b-2 border-indigo-600 bg-indigo-50'
                : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
                }`}
            >
              律师登录
            </button>
            <button
              onClick={() => handleSwitchMode()}
              className={`flex-1 py-4 text-center font-medium transition-colors ${!isLogin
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
              {!isLogin && (
                <>
                  {/* Name */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      律师姓名 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <User className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.name}
                        onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.name ? 'border-red-300' : 'border-gray-300'
                          }`}
                        placeholder="请输入真实姓名"
                      />
                    </div>
                    {errors.name && (
                      <p className="mt-1 text-sm text-red-600">{errors.name}</p>
                    )}
                  </div>

                  {/* Law Firm */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      所在律所 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <Building2 className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.lawFirm}
                        onChange={(e) => setFormData(prev => ({ ...prev, lawFirm: e.target.value }))}
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.lawFirm ? 'border-red-300' : 'border-gray-300'
                          }`}
                        placeholder="例如：北京市某某律师事务所"
                      />
                    </div>
                    {errors.lawFirm && (
                      <p className="mt-1 text-sm text-red-600">{errors.lawFirm}</p>
                    )}
                  </div>

                  {/* License Number */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      律师证号 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <CreditCard className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.licenseNumber}
                        onChange={(e) => setFormData(prev => ({ ...prev, licenseNumber: e.target.value }))}
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.licenseNumber ? 'border-red-300' : 'border-gray-300'
                          }`}
                        placeholder="14位律师证号"
                        maxLength={14}
                      />
                    </div>
                    {errors.licenseNumber && (
                      <p className="mt-1 text-sm text-red-600">{errors.licenseNumber}</p>
                    )}
                  </div>

                  {/* Phone */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      联系电话 <span className="text-red-500">*</span>
                    </label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="tel"
                        value={formData.phone}
                        onChange={(e) => setFormData(prev => ({ ...prev, phone: e.target.value }))}
                        className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.phone ? 'border-red-300' : 'border-gray-300'
                          }`}
                        placeholder="请输入手机号"
                        maxLength={11}
                      />
                    </div>
                    {errors.phone && (
                      <p className="mt-1 text-sm text-red-600">{errors.phone}</p>
                    )}
                  </div>

                  {/* Specialties */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      专业领域 <span className="text-red-500">*</span>
                    </label>
                    <div className="grid grid-cols-3 gap-2">
                      {SPECIALTIES.map((specialty) => (
                        <button
                          key={specialty}
                          type="button"
                          onClick={() => toggleSpecialty(specialty)}
                          className={`px-3 py-2 text-sm rounded-lg border transition-colors ${selectedSpecialties.includes(specialty)
                            ? 'bg-indigo-600 text-white border-indigo-600'
                            : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                            }`}
                        >
                          {specialty}
                        </button>
                      ))}
                    </div>
                    {errors.specialties && (
                      <p className="mt-1 text-sm text-red-600">{errors.specialties}</p>
                    )}
                  </div>

                  {/* Invitation Code (Hidden, captured from URL) */}
                  {/* <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      邀请码 (选填)
                    </label>
                    <div className="relative">
                      <Shield className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                      <input
                        type="text"
                        value={formData.invitationCode}
                        onChange={(e: React.ChangeEvent<HTMLInputElement>) => setFormData(prev => ({ ...prev, invitationCode: e.target.value }))}
                        className="w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 border-gray-300"
                        placeholder="如有邀请码，请输入"
                      />
                    </div>
                  </div> */}
                </>
              )}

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
                    onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                    className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.email ? 'border-red-300' : 'border-gray-300'
                      }`}
                    placeholder="your@email.com"
                  />
                </div>
                {errors.email && (
                  <p className="mt-1 text-sm text-red-600">{errors.email}</p>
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
                    onChange={(e) => setFormData(prev => ({ ...prev, password: e.target.value }))}
                    className={`w-full pl-11 pr-11 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.password ? 'border-red-300' : 'border-gray-300'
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
                  <p className="mt-1 text-sm text-red-600">{errors.password}</p>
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
                      onChange={(e) => setFormData(prev => ({ ...prev, confirmPassword: e.target.value }))}
                      className={`w-full pl-11 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 ${errors.confirmPassword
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
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              className="w-full mt-6 bg-indigo-600 text-white py-3 rounded-lg font-medium hover:bg-indigo-700 transition-colors shadow-lg shadow-indigo-600/30"
            >
              {isLogin ? '登录' : '注册'}
            </button>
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

        {/* Demo Hint */}
        <div className="mt-4 text-center">
          <p className="text-sm text-gray-500">
            演示提示：输入符合格式的信息即可{isLogin ? '登录' : '注册'}
          </p>
        </div>
      </div>
    </div>
  );
}

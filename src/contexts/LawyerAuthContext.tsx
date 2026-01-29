import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface Lawyer {
  id: string;
  email: string;
  name: string;
  lawFirm: string;
  licenseNumber: string;
  specialties: string[];
  phone: string;
  verified: boolean;
  createdAt: Date;
  rating?: number;
  caseCount?: number;
  reviewCount?: number;
  location?: string;
  introduction?: string;
}

interface Session {
  access_token: string;
  refresh_token: string;
}

interface LawyerAuthContextType {
  lawyer: Lawyer | null;
  session: Session | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: {
    name: string;
    email: string;
    password: string;
    lawFirm: string;
    licenseNumber: string;
    specialties: string[];
    phone: string;
  }, invitationCode?: string) => Promise<void>;
  updateProfile: (data: Partial<Lawyer>) => Promise<void>;
  logout: () => void;
  requestCode: (email: string, role: string, captchaToken: string) => Promise<void>;
  verifyCode: (email: string, role: string, code: string) => Promise<void>;
}

const LawyerAuthContext = createContext<LawyerAuthContextType | undefined>(undefined);

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function LawyerAuthProvider({ children }: { children: ReactNode }) {
  const [lawyer, setLawyer] = useState<Lawyer | null>(null);
  const [session, setSession] = useState<Session | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    const storedLawyer = localStorage.getItem('legal_ai_lawyer');
    const storedSession = localStorage.getItem('legal_ai_lawyer_session');

    if (storedLawyer && storedSession) {
      try {
        const lawyerData = JSON.parse(storedLawyer);
        const sessionData = JSON.parse(storedSession);
        setLawyer(lawyerData);
        setSession(sessionData);

        // Verify session is still valid
        verifySession(sessionData.access_token);
      } catch (error) {
        console.error('Failed to parse stored lawyer auth data:', error);
        localStorage.removeItem('legal_ai_lawyer');
        localStorage.removeItem('legal_ai_lawyer_session');
      }
    }
    setIsLoading(false);
  }, []);

  const verifySession = async (accessToken: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/lawyer/auth/me`, {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
        },
      });

      if (!response.ok) {
        // Session expired, clear local data
        setLawyer(null);
        setSession(null);
        localStorage.removeItem('legal_ai_lawyer');
        localStorage.removeItem('legal_ai_lawyer_session');
      }
    } catch (error) {
      console.error('Failed to verify lawyer session:', error);
    }
  };

  const login = async (email: string, password: string) => {
    const response = await fetch(`${API_BASE}/api/lawyer/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || data.error || '登录失败');
    }

    const lawyerData: Lawyer = {
      id: data.lawyer.id,
      email: data.lawyer.email,
      name: data.lawyer.name,
      lawFirm: data.lawyer.law_firm || data.lawyer.lawFirm,
      licenseNumber: data.lawyer.license_number || data.lawyer.licenseNumber,
      specialties: data.lawyer.specialties,
      phone: data.lawyer.phone,
      verified: data.lawyer.verified,
      createdAt: new Date(data.lawyer.created_at || data.lawyer.createdAt),
      rating: data.lawyer.rating,
      caseCount: data.lawyer.case_count || data.lawyer.caseCount,
      reviewCount: data.lawyer.review_count || data.lawyer.reviewCount,
    };

    const sessionData: Session = {
      access_token: data.session.access_token,
      refresh_token: data.session.token_type,
    };

    setLawyer(lawyerData);
    setSession(sessionData);
    localStorage.setItem('legal_ai_lawyer', JSON.stringify(lawyerData));
    localStorage.setItem('legal_ai_lawyer_session', JSON.stringify(sessionData));
  };

  const register = async (data: {
    name: string;
    email: string;
    password: string;
    lawFirm: string;
    licenseNumber: string;
    specialties: string[];
    phone: string;
    location?: string;
    introduction?: string;
  }, invitationCode?: string) => {
    // First, register the lawyer
    let url = `${API_BASE}/api/lawyer/auth/register`;
    if (invitationCode) {
      url += `?invitation_code=${encodeURIComponent(invitationCode)}`;
    }

    const registerResponse = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    const registerData = await registerResponse.json();

    if (!registerResponse.ok) {
      throw new Error(registerData.detail || registerData.error || '注册失败');
    }

    // After registration, the lawyer is NOT verified yet.
    // They will be redirected to login and then prompted for verification.
  };

  const requestCode = async (email: string, role: string, captchaToken: string) => {
    const response = await fetch(`${API_BASE}/api/auth/request-verification`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, role, captchaToken }),
    });

    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || '请求验证码失败');
    }
  };

  const verifyCode = async (email: string, role: string, code: string) => {
    const response = await fetch(`${API_BASE}/api/auth/verify-code`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, role, code }),
    });

    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || '验证失败');
    }
  };

  const updateProfile = async (data: Partial<Lawyer>) => {
    if (!session?.access_token) throw new Error('未登录');

    const response = await fetch(`${API_BASE}/api/lawyer/profile`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${session.access_token}`,
      },
      body: JSON.stringify(data),
    });

    const responseData = await response.json();

    if (!response.ok) {
      throw new Error(responseData.detail || '更新失败');
    }

    // Update local state
    const updatedLawyer: Lawyer = {
      ...lawyer!,
      name: responseData.name,
      lawFirm: responseData.law_firm || responseData.lawFirm,
      licenseNumber: responseData.license_number || responseData.licenseNumber,
      phone: responseData.phone,
      location: responseData.location,
      introduction: responseData.introduction,
      specialties: responseData.specialties,
      // Keep other fields as is or update if returned
    };

    setLawyer(updatedLawyer);
    localStorage.setItem('legal_ai_lawyer', JSON.stringify(updatedLawyer));
  };

  const logout = () => {
    setLawyer(null);
    setSession(null);
    localStorage.removeItem('legal_ai_lawyer');
    localStorage.removeItem('legal_ai_lawyer_session');
  };

  return (
    <LawyerAuthContext.Provider value={{ lawyer, session, isLoading, login, register, updateProfile, logout, requestCode, verifyCode }}>
      {children}
    </LawyerAuthContext.Provider>
  );
}

export function useLawyerAuth() {
  const context = useContext(LawyerAuthContext);
  // Return safe fallback if used outside LawyerAuthProvider (e.g., in user mode)
  if (context === undefined) {
    return {
      lawyer: null,
      session: null,
      isLoading: false,
      login: async () => { throw new Error('LawyerAuthProvider not available'); },
      register: async () => { throw new Error('LawyerAuthProvider not available'); },
      updateProfile: async () => { throw new Error('LawyerAuthProvider not available'); },
      logout: () => { },
      requestCode: async () => { throw new Error('LawyerAuthProvider not available'); },
      verifyCode: async () => { throw new Error('LawyerAuthProvider not available'); },
    };
  }
  return context;
}
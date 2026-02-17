import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { createAuthContext, BaseUser, Session } from './auth/createAuthContext';

// ============================================================================
// Lawyer Type Definition
// ============================================================================

interface Lawyer extends BaseUser {
  lawFirm: string;
  licenseNumber: string;
  specialties: string[];
  phone: string;
  verified: boolean;
  rating?: number;
  caseCount?: number;
  reviewCount?: number;
  location?: string;
  introduction?: string;
}

interface LawyerRegisterData {
  name: string;
  email: string;
  password: string;
  lawFirm: string;
  licenseNumber: string;
  specialties: string[];
  phone: string;
  location?: string;
  introduction?: string;
}

// ============================================================================
// Create Auth Context using Factory
// ============================================================================

const { AuthProvider: BaseLawyerAuthProvider, useAuthHook } = createAuthContext<
  Lawyer,
  LawyerRegisterData
>({
  role: 'lawyer',
  apiPrefix: '/api/lawyer/auth',
  storageKeys: { user: 'legal_ai_lawyer', session: 'legal_ai_lawyer_session' },
  parseUserData: data => ({
    id: data.id as string,
    email: data.email as string,
    name: data.name as string,
    lawFirm: (data.law_firm || data.lawFirm) as string,
    licenseNumber: (data.license_number || data.licenseNumber) as string,
    specialties: data.specialties as string[],
    phone: data.phone as string,
    verified: data.verified as boolean,
    createdAt: new Date((data.created_at || data.createdAt) as string),
    rating: data.rating as number | undefined,
    caseCount: (data.case_count || data.caseCount) as number | undefined,
    reviewCount: (data.review_count || data.reviewCount) as number | undefined,
    location: data.location as string | undefined,
    introduction: data.introduction as string | undefined,
  }),
  hasRegistration: true,
  hasVerification: true,
  registerFn: async (data: LawyerRegisterData, invitationCode?: string) => {
    let url = `${API_BASE}/api/lawyer/auth/register`;
    if (invitationCode) {
      url += `?invitation_code=${encodeURIComponent(invitationCode)}`;
    }

    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    const responseData = await response.json();

    if (!response.ok) {
      throw new Error(responseData.detail || responseData.error || '注册失败');
    }
  },
});

// ============================================================================
// Extended Lawyer Auth Hook with updateProfile
// ============================================================================

interface LawyerAuthContextType {
  lawyer: Lawyer | null;
  session: Session | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (
    data: LawyerRegisterData,
    invitationCode?: string,
  ) => Promise<void>;
  updateProfile: (data: Partial<Lawyer>) => Promise<void>;
  logout: () => void;
  requestCode: (
    email: string,
    role: string,
    captchaToken: string,
  ) => Promise<void>;
  verifyCode: (email: string, role: string, code: string) => Promise<void>;
}

export function useLawyerAuth(): LawyerAuthContextType {
  const baseAuth = useAuthHook();
  const [localLawyer, setLocalLawyer] = useState<Lawyer | null>(null);

  // Use localLawyer if we've updated it, otherwise use the one from context
  const lawyer = localLawyer || baseAuth.user;

  const updateProfile = useCallback(
    async (data: Partial<Lawyer>) => {
      if (!baseAuth.session?.access_token) throw new Error('未登录');

      const response = await fetch(`${API_BASE}/api/lawyer/profile`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${baseAuth.session.access_token}`,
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
        licenseNumber:
          responseData.license_number || responseData.licenseNumber,
        phone: responseData.phone,
        location: responseData.location,
        introduction: responseData.introduction,
        specialties: responseData.specialties,
      };

      setLocalLawyer(updatedLawyer);
      localStorage.setItem('legal_ai_lawyer', JSON.stringify(updatedLawyer));
    },
    [baseAuth.session, lawyer],
  );

  return {
    lawyer,
    session: baseAuth.session,
    isLoading: baseAuth.isLoading,
    login: baseAuth.login,
    register: baseAuth.register!,
    updateProfile,
    logout: baseAuth.logout,
    requestCode: baseAuth.requestCode!,
    verifyCode: baseAuth.verifyCode!,
  };
}

// ============================================================================
// Exports (maintain backward compatibility)
// ============================================================================

export { BaseLawyerAuthProvider as LawyerAuthProvider };

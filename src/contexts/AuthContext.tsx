import { API_BASE } from '../utils/api';
import { createAuthContext, BaseUser } from './auth/createAuthContext';

// ============================================================================
// User Type Definition
// ============================================================================

interface User extends BaseUser {
  // User has the same fields as BaseUser
}

interface UserRegisterData {
  name: string;
  email: string;
  password: string;
}

// ============================================================================
// Create Auth Context using Factory
// ============================================================================

const { AuthProvider, useAuthHook } = createAuthContext<User, UserRegisterData>(
  {
    role: 'user',
    apiPrefix: '/api/auth',
    storageKeys: { user: 'legal_ai_user', session: 'legal_ai_session' },
    parseUserData: data => ({
      id: data.id as string,
      email: data.email as string,
      name: data.name as string,
      createdAt: new Date((data.created_at || data.createdAt) as string),
    }),
    hasRegistration: true,
    hasVerification: true,
    registerFn: async (data: UserRegisterData, invitationCode?: string) => {
      let url = `${API_BASE}/api/auth/register`;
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
        throw new Error(
          responseData.detail || responseData.error || '注册失败',
        );
      }
      // After registration, the user is NOT verified yet.
      // They will be redirected to login and then prompted for verification.
    },
  },
);

// ============================================================================
// Exports (maintain backward compatibility)
// ============================================================================

export { AuthProvider };

export function useAuth() {
  return useAuthHook();
}

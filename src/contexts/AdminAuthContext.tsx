import { createAuthContext, BaseUser } from './auth/createAuthContext';

// ============================================================================
// Admin Type Definition
// ============================================================================

interface Admin extends BaseUser {
    // Admin has the same fields as BaseUser
}

// ============================================================================
// Create Auth Context using Factory
// ============================================================================

const { AuthProvider: AdminAuthProvider, useAuthHook } = createAuthContext<Admin>({
    role: 'admin',
    apiPrefix: '/api/admin/auth',
    storageKeys: { user: 'legal_ai_admin', session: 'legal_ai_admin_session' },
    parseUserData: (data) => ({
        id: data.id as string,
        email: data.email as string,
        name: data.name as string,
        createdAt: new Date((data.created_at || data.createdAt) as string),
    }),
    hasRegistration: false,
    hasVerification: false,
});

// ============================================================================
// Exports (maintain backward compatibility)
// ============================================================================

export { AdminAuthProvider };

export function useAdminAuth() {
    const auth = useAuthHook();
    return {
        admin: auth.user,
        session: auth.session,
        isLoading: auth.isLoading,
        login: auth.login,
        logout: auth.logout,
    };
}

import { createContext, useContext, useState, useEffect, ReactNode, Context } from 'react';
import { API_BASE } from '../../utils/api';

// ============================================================================
// Common Types
// ============================================================================

export interface Session {
    access_token: string;
    token_type: string;
}

export interface BaseUser {
    id: string;
    email: string;
    name: string;
    createdAt: Date;
}

// ============================================================================
// Factory Configuration
// ============================================================================

export interface AuthConfig<TUser extends BaseUser, TRegisterData = never> {
    /** Role identifier for logging and verification */
    role: 'user' | 'lawyer' | 'admin';
    /** API prefix, e.g., '/api/auth', '/api/lawyer/auth' */
    apiPrefix: string;
    /** localStorage keys for user and session data */
    storageKeys: { user: string; session: string };
    /** Parse API response to TUser */
    parseUserData: (data: Record<string, unknown>) => TUser;
    /** Parse session response to Session */
    parseSessionData?: (data: Record<string, unknown>) => Session;
    /** Whether registration is supported */
    hasRegistration?: boolean;
    /** Whether verification (email code) is supported */
    hasVerification?: boolean;
    /** Register function (if hasRegistration is true) */
    registerFn?: (data: TRegisterData, invitationCode?: string) => Promise<void>;
}

// ============================================================================
// Context Type Definitions
// ============================================================================

export interface AuthContextType<TUser extends BaseUser, TRegisterData = never> {
    user: TUser | null;
    session: Session | null;
    isLoading: boolean;
    login: (email: string, password: string) => Promise<void>;
    logout: () => void;
    register?: (data: TRegisterData, invitationCode?: string) => Promise<void>;
    requestCode?: (email: string, role: string, captchaToken: string) => Promise<void>;
    verifyCode?: (email: string, role: string, code: string) => Promise<void>;
}

// ============================================================================
// Factory Function
// ============================================================================

export function createAuthContext<TUser extends BaseUser, TRegisterData = never>(
    config: AuthConfig<TUser, TRegisterData>
) {
    const AuthContext = createContext<AuthContextType<TUser, TRegisterData> | undefined>(undefined);

    function AuthProvider({ children }: { children: ReactNode }) {
        const [user, setUser] = useState<TUser | null>(null);
        const [session, setSession] = useState<Session | null>(null);
        const [isLoading, setIsLoading] = useState(true);

        // Check for existing session on mount
        useEffect(() => {
            const storedUser = localStorage.getItem(config.storageKeys.user);
            const storedSession = localStorage.getItem(config.storageKeys.session);

            if (storedUser && storedSession) {
                try {
                    const userData = JSON.parse(storedUser) as TUser;
                    const sessionData = JSON.parse(storedSession) as Session;
                    setUser(userData);
                    setSession(sessionData);

                    // Verify session is still valid
                    verifySession(sessionData.access_token);
                } catch (error) {
                    console.error(`Failed to parse stored ${config.role} auth data:`, error);
                    clearStorage();
                }
            }
            setIsLoading(false);
        }, []);

        const clearStorage = () => {
            localStorage.removeItem(config.storageKeys.user);
            localStorage.removeItem(config.storageKeys.session);
        };

        const verifySession = async (accessToken: string) => {
            try {
                const response = await fetch(`${API_BASE}${config.apiPrefix}/me`, {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                    },
                });

                if (!response.ok) {
                    // Session expired, clear local data
                    setUser(null);
                    setSession(null);
                    clearStorage();
                }
            } catch (error) {
                console.error(`Failed to verify ${config.role} session:`, error);
            }
        };

        const login = async (email: string, password: string) => {
            const response = await fetch(`${API_BASE}${config.apiPrefix}/login`, {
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

            // Parse user data using role-specific parser
            const userKey = config.role === 'admin' ? 'admin' : config.role === 'lawyer' ? 'lawyer' : 'user';
            const userData = config.parseUserData(data[userKey]);

            // Parse session data
            const sessionData: Session = config.parseSessionData
                ? config.parseSessionData(data.session)
                : {
                    access_token: data.session.access_token,
                    token_type: data.session.token_type,
                };

            setUser(userData);
            setSession(sessionData);
            localStorage.setItem(config.storageKeys.user, JSON.stringify(userData));
            localStorage.setItem(config.storageKeys.session, JSON.stringify(sessionData));
        };

        const logout = () => {
            setUser(null);
            setSession(null);
            clearStorage();
        };

        // Verification functions (shared across user and lawyer)
        const requestCode = config.hasVerification
            ? async (email: string, role: string, captchaToken: string) => {
                const response = await fetch(`${API_BASE}/api/auth/request-verification`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ email, role, captchaToken }),
                });

                if (!response.ok) {
                    const responseData = await response.json();
                    throw new Error(responseData.detail || '请求验证码失败');
                }
            }
            : undefined;

        const verifyCode = config.hasVerification
            ? async (email: string, role: string, code: string) => {
                const response = await fetch(`${API_BASE}/api/auth/verify-code`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ email, role, code }),
                });

                if (!response.ok) {
                    const responseData = await response.json();
                    throw new Error(responseData.detail || '验证失败');
                }
            }
            : undefined;

        const contextValue: AuthContextType<TUser, TRegisterData> = {
            user,
            session,
            isLoading,
            login,
            logout,
            ...(config.hasRegistration && config.registerFn ? { register: config.registerFn } : {}),
            ...(requestCode ? { requestCode } : {}),
            ...(verifyCode ? { verifyCode } : {}),
        };

        return (
            <AuthContext.Provider value={contextValue}>
                {children}
            </AuthContext.Provider>
        );
    }

    function useAuthHook(): AuthContextType<TUser, TRegisterData> {
        const context = useContext(AuthContext);
        if (context === undefined) {
            // Return safe fallback if used outside Provider
            return {
                user: null,
                session: null,
                isLoading: false,
                login: async () => { throw new Error(`${config.role} AuthProvider not available`); },
                logout: () => { },
                ...(config.hasRegistration ? { register: async () => { throw new Error(`${config.role} AuthProvider not available`); } } : {}),
                ...(config.hasVerification ? {
                    requestCode: async () => { throw new Error(`${config.role} AuthProvider not available`); },
                    verifyCode: async () => { throw new Error(`${config.role} AuthProvider not available`); },
                } : {}),
            } as AuthContextType<TUser, TRegisterData>;
        }
        return context;
    }

    return {
        AuthContext,
        AuthProvider,
        useAuthHook,
    };
}

// ============================================================================
// Registration Helper
// ============================================================================

export async function createRegisterFunction<TRegisterData>(
    apiPrefix: string,
    prepareBody: (data: TRegisterData) => Record<string, unknown>
) {
    return async (data: TRegisterData, invitationCode?: string) => {
        let url = `${API_BASE}${apiPrefix}/register`;
        if (invitationCode) {
            url += `?invitation_code=${encodeURIComponent(invitationCode)}`;
        }

        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(prepareBody(data)),
        });

        const responseData = await response.json();

        if (!response.ok) {
            throw new Error(responseData.detail || responseData.error || '注册失败');
        }
    };
}

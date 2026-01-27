import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface Admin {
    id: string;
    email: string;
    name: string;
    createdAt: Date;
}

interface Session {
    access_token: string;
    token_type: string;
}

interface AdminAuthContextType {
    admin: Admin | null;
    session: Session | null;
    isLoading: boolean;
    login: (email: string, password: string) => Promise<void>;
    logout: () => void;
}

const AdminAuthContext = createContext<AdminAuthContextType | undefined>(undefined);

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function AdminAuthProvider({ children }: { children: ReactNode }) {
    const [admin, setAdmin] = useState<Admin | null>(null);
    const [session, setSession] = useState<Session | null>(null);
    const [isLoading, setIsLoading] = useState(true);

    // Check for existing session on mount
    useEffect(() => {
        const storedAdmin = localStorage.getItem('legal_ai_admin');
        const storedSession = localStorage.getItem('legal_ai_admin_session');

        if (storedAdmin && storedSession) {
            try {
                const adminData = JSON.parse(storedAdmin);
                const sessionData = JSON.parse(storedSession);
                setAdmin(adminData);
                setSession(sessionData);

                // Verify session is still valid
                verifySession(sessionData.access_token);
            } catch (error) {
                console.error('Failed to parse stored admin auth data:', error);
                localStorage.removeItem('legal_ai_admin');
                localStorage.removeItem('legal_ai_admin_session');
            }
        }
        setIsLoading(false);
    }, []);

    const verifySession = async (accessToken: string) => {
        try {
            const response = await fetch(`${API_BASE}/api/admin/auth/me`, {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                },
            });

            if (!response.ok) {
                // Session expired, clear local data
                setAdmin(null);
                setSession(null);
                localStorage.removeItem('legal_ai_admin');
                localStorage.removeItem('legal_ai_admin_session');
            }
        } catch (error) {
            console.error('Failed to verify admin session:', error);
        }
    };

    const login = async (email: string, password: string) => {
        const response = await fetch(`${API_BASE}/api/admin/auth/login`, {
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

        const adminData: Admin = {
            id: data.admin.id,
            email: data.admin.email,
            name: data.admin.name,
            createdAt: new Date(data.admin.created_at || data.admin.createdAt),
        };

        const sessionData: Session = {
            access_token: data.session.access_token,
            token_type: data.session.token_type,
        };

        setAdmin(adminData);
        setSession(sessionData);
        localStorage.setItem('legal_ai_admin', JSON.stringify(adminData));
        localStorage.setItem('legal_ai_admin_session', JSON.stringify(sessionData));
    };

    const logout = () => {
        setAdmin(null);
        setSession(null);
        localStorage.removeItem('legal_ai_admin');
        localStorage.removeItem('legal_ai_admin_session');
    };

    return (
        <AdminAuthContext.Provider value={{ admin, session, isLoading, login, logout }}>
            {children}
        </AdminAuthContext.Provider>
    );
}

export function useAdminAuth() {
    const context = useContext(AdminAuthContext);
    if (context === undefined) {
        return {
            admin: null,
            session: null,
            isLoading: false,
            login: async () => { throw new Error('AdminAuthProvider not available'); },
            logout: () => { },
        };
    }
    return context;
}

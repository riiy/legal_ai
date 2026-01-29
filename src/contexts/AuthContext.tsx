import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface User {
  id: string;
  email: string;
  name: string;
  createdAt: Date;
}

interface Session {
  access_token: string;
  refresh_token: string;
}

interface AuthContextType {
  user: User | null;
  session: Session | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string, invitationCode?: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [session, setSession] = useState<Session | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    const storedUser = localStorage.getItem('legal_ai_user');
    const storedSession = localStorage.getItem('legal_ai_session');

    if (storedUser && storedSession) {
      try {
        const userData = JSON.parse(storedUser);
        const sessionData = JSON.parse(storedSession);
        setUser(userData);
        setSession(sessionData);

        // Verify session is still valid
        verifySession(sessionData.access_token);
      } catch (error) {
        console.error('Failed to parse stored auth data:', error);
        localStorage.removeItem('legal_ai_user');
        localStorage.removeItem('legal_ai_session');
      }
    }
    setIsLoading(false);
  }, []);

  const verifySession = async (accessToken: string) => {
    try {
      const response = await fetch(`${API_BASE}/api/auth/me`, {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
        },
      });

      if (!response.ok) {
        // Session expired, clear local data
        setUser(null);
        setSession(null);
        localStorage.removeItem('legal_ai_user');
        localStorage.removeItem('legal_ai_session');
      }
    } catch (error) {
      console.error('Failed to verify session:', error);
    }
  };

  const login = async (email: string, password: string) => {
    const response = await fetch(`${API_BASE}/api/auth/login`, {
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

    const userData: User = {
      id: data.user.id,
      email: data.user.email,
      name: data.user.name,
      createdAt: new Date(data.user.created_at || data.user.createdAt),
    };

    const sessionData: Session = {
      access_token: data.session.access_token,
      refresh_token: data.session.token_type, // Backend returns token_type, fitting into simple session structure
    };

    setUser(userData);
    setSession(sessionData);
    localStorage.setItem('legal_ai_user', JSON.stringify(userData));
    localStorage.setItem('legal_ai_session', JSON.stringify(sessionData));
  };

  const register = async (name: string, email: string, password: string, invitationCode?: string) => {
    // First, register the user
    // Build URL with query param if code exists
    let url = `${API_BASE}/api/auth/register`;
    if (invitationCode) {
      url += `?invitation_code=${encodeURIComponent(invitationCode)}`;
    }

    const registerResponse = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ name, email, password }),
    });

    const registerData = await registerResponse.json();

    if (!registerResponse.ok) {
      throw new Error(registerData.detail || registerData.error || '注册失败');
    }

    // After registration, the user is NOT verified yet.
    // They will be redirected to login and then prompted for verification.
    // So we don't auto-login here anymore or handle it in the App level.
  };

  const logout = () => {
    setUser(null);
    setSession(null);
    localStorage.removeItem('legal_ai_user');
    localStorage.removeItem('legal_ai_session');
  };

  return (
    <AuthContext.Provider value={{ user, session, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  // Return safe fallback if used outside AuthProvider (e.g., in lawyer mode)
  if (context === undefined) {
    return {
      user: null,
      session: null,
      isLoading: false,
      login: async () => { throw new Error('AuthProvider not available'); },
      register: async () => { throw new Error('AuthProvider not available'); },
      logout: () => { },
    };
  }
  return context;
}

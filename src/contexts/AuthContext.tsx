import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface User {
  id: string;
  email: string;
  name: string;
  createdAt: Date;
}

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Check for existing session on mount
  useEffect(() => {
    const storedUser = localStorage.getItem('legal_ai_user');
    if (storedUser) {
      try {
        const userData = JSON.parse(storedUser);
        setUser(userData);
      } catch (error) {
        console.error('Failed to parse user data:', error);
        localStorage.removeItem('legal_ai_user');
      }
    }
    setIsLoading(false);
  }, []);

  const login = async (email: string, password: string) => {
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 800));

    // In a real app, this would validate credentials with a backend
    // For demo, we'll check if user exists in localStorage or create mock user
    const existingUsers = JSON.parse(
      localStorage.getItem('legal_ai_users') || '[]'
    );
    const existingUser = existingUsers.find((u: any) => u.email === email);

    if (!existingUser) {
      throw new Error('用户不存在，请先注册');
    }

    // In real app, would verify password hash
    if (existingUser.password !== password) {
      throw new Error('密码错误');
    }

    const userData: User = {
      id: existingUser.id,
      email: existingUser.email,
      name: existingUser.name,
      createdAt: new Date(existingUser.createdAt),
    };

    setUser(userData);
    localStorage.setItem('legal_ai_user', JSON.stringify(userData));
  };

  const register = async (name: string, email: string, password: string) => {
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 800));

    // Check if user already exists
    const existingUsers = JSON.parse(
      localStorage.getItem('legal_ai_users') || '[]'
    );
    if (existingUsers.find((u: any) => u.email === email)) {
      throw new Error('该邮箱已被注册');
    }

    // Create new user
    const newUser = {
      id: Math.random().toString(36).substr(2, 9),
      email,
      name,
      password, // In real app, this would be hashed
      createdAt: new Date().toISOString(),
    };

    existingUsers.push(newUser);
    localStorage.setItem('legal_ai_users', JSON.stringify(existingUsers));

    const userData: User = {
      id: newUser.id,
      email: newUser.email,
      name: newUser.name,
      createdAt: new Date(newUser.createdAt),
    };

    setUser(userData);
    localStorage.setItem('legal_ai_user', JSON.stringify(userData));
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('legal_ai_user');
  };

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

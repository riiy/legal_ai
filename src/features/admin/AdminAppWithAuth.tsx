import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAdminAuth } from '../../contexts/AdminAuthContext';
import { AdminAuthPage } from '../auth/AdminAuthPage';
import { AdminDashboard } from './AdminDashboard';
import { Shield } from 'lucide-react';

export function AdminAppWithAuth() {
    const { admin, isLoading, login } = useAdminAuth();
    const navigate = useNavigate();
    const [error, setError] = useState('');

    const handleLogin = async (email: string, password: string) => {
        try {
            setError('');
            await login(email, password);
        } catch (err) {
            setError(err instanceof Error ? err.message : '登录失败');
        }
    };

    const handleBackToUser = () => {
        navigate('/');
    };

    if (isLoading) {
        return (
            <div className="min-h-screen bg-slate-900 flex items-center justify-center">
                <div className="text-center">
                    <Shield className="w-12 h-12 text-purple-500 animate-pulse mx-auto mb-4" />
                    <p className="text-gray-400">加载中...</p>
                </div>
            </div>
        );
    }

    if (!admin) {
        return (
            <>
                <AdminAuthPage onLogin={handleLogin} onBackToUser={handleBackToUser} />
                {error && (
                    <div className="fixed top-4 right-4 bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg shadow-lg z-50">
                        {error}
                    </div>
                )}
            </>
        );
    }

    return <AdminDashboard />;
}

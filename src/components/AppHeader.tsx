import { User, LogOut, History } from 'lucide-react';
import logoImg from '../assets/logo.png';

interface AppHeaderProps {
    userName?: string;
    showMyCases?: boolean;
    onShowProfile?: () => void;
    onLogout?: () => void;
    onBackToConsult?: () => void;
    showBackButton?: boolean;
}

export function AppHeader({
    userName,
    showMyCases = true,
    onShowProfile,
    onLogout,
    onBackToConsult,
    showBackButton = false,
}: AppHeaderProps) {
    return (
        <header className="bg-white border-b border-gray-200">
            <div className="max-w-6xl mx-auto px-6 py-4">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-lg flex items-center justify-center overflow-hidden">
                            <img src={logoImg} alt="AI法律助手" className="w-full h-full object-cover" />
                        </div>
                        <div>
                            <h1 className="font-semibold text-gray-900">AI法律助手</h1>
                            <p className="text-sm text-gray-500">智能法律咨询服务</p>
                        </div>
                    </div>

                    {showBackButton && onBackToConsult ? (
                        <button
                            onClick={onBackToConsult}
                            className="px-4 py-2 text-sm text-gray-600 hover:text-gray-900 transition-colors"
                        >
                            返回咨询
                        </button>
                    ) : (
                        <div className="flex items-center gap-3">
                            {showMyCases && onShowProfile && (
                                <button
                                    onClick={onShowProfile}
                                    className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                                >
                                    <History className="w-4 h-4" />
                                    我的案件
                                </button>
                            )}
                            {userName && (
                                <div className="flex items-center gap-2 px-3 py-2 bg-gray-100 rounded-lg">
                                    <User className="w-4 h-4 text-gray-600" />
                                    <span className="text-sm text-gray-700">{userName}</span>
                                </div>
                            )}
                            {onLogout && (
                                <button
                                    onClick={onLogout}
                                    className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                                    title="退出登录"
                                >
                                    <LogOut className="w-4 h-4" />
                                </button>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </header>
    );
}

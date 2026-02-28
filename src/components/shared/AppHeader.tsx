import {
  User,
  LogOut,
  History,
  Coins,
  MessageCircle,
  Plus,
  TrendingUp,
} from 'lucide-react';
import { Button } from '../../components/ui/button';
import logoImg from '../../assets/logo.png';

interface AppHeaderProps {
  userName?: string;
  onLogout?: () => void;
  activeTab?: 'consult' | 'cases' | 'points' | 'messages' | 'progress';
  onTabChange?: (
    tab: 'consult' | 'cases' | 'points' | 'messages' | 'progress',
  ) => void;
  unreadMessagesCount?: number;
  onNewCase?: () => void;
}

export function AppHeader({
  userName,
  onLogout,
  activeTab = 'consult',
  onTabChange,
  unreadMessagesCount = 0,
  onNewCase,
}: AppHeaderProps) {
  return (
    <header className="bg-white/90 backdrop-blur-xl border-b border-gray-200/50 sticky top-0 z-50 transition-all duration-300 shadow-sm">
      <div className="max-w-6xl mx-auto px-4 md:px-6 py-3 md:py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3 group cursor-default">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-50 to-indigo-50/80 border border-blue-100/80 flex items-center justify-center p-2 shadow-sm relative overflow-hidden transition-all duration-300 group-hover:shadow-md group-hover:border-blue-200">
              <div className="absolute inset-0 bg-blue-100/0 group-hover:bg-blue-100/30 transition-colors duration-300"></div>
              <img
                src={logoImg}
                alt="AI法律助手"
                className="w-full h-full object-contain relative z-10 drop-shadow-sm transition-transform duration-300 group-hover:scale-105"
              />
            </div>
            <div className="flex flex-col">
              <h1 className="font-bold text-gray-900 text-sm md:text-base tracking-tight transition-colors duration-300 group-hover:text-blue-900">
                AI法律助手
              </h1>
              <p className="text-[11px] md:text-xs text-blue-600/80 font-medium hidden md:block">
                智能法律咨询服务
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 md:gap-4">
            {onNewCase && (
              <Button
                variant="default"
                size="sm"
                onClick={onNewCase}
                className={`rounded-full px-4 h-9 transition-all duration-300 ${
                  activeTab === 'consult'
                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white shadow hover:shadow-md transform hover:-translate-y-0.5 border-none'
                    : 'bg-white text-blue-600 border border-blue-200 hover:bg-blue-50 hover:border-blue-300 hover:shadow-sm'
                }`}
              >
                <Plus
                  className={`w-4 h-4 mr-1 md:mr-1.5 ${activeTab === 'consult' ? 'text-white' : 'text-blue-500'}`}
                />
                <span className="font-semibold text-sm">新建咨询</span>
              </Button>
            )}

            {onTabChange && (
              <div className="flex items-center bg-gray-100/80 p-1.5 rounded-full border border-gray-200/60 shadow-inner">
                <button
                  onClick={() => onTabChange('cases')}
                  className={`flex items-center gap-1.5 px-3 md:px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                    activeTab === 'cases'
                      ? 'bg-white text-blue-700 shadow-sm ring-1 ring-black/5'
                      : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200/50'
                  }`}
                >
                  <History
                    className={`w-4 h-4 ${activeTab === 'cases' ? 'text-blue-600' : ''}`}
                  />
                  <span className="hidden sm:inline">我的案件</span>
                </button>

                <button
                  onClick={() => onTabChange('points')}
                  className={`flex items-center gap-1.5 px-3 md:px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                    activeTab === 'points'
                      ? 'bg-white text-blue-700 shadow-sm ring-1 ring-black/5'
                      : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200/50'
                  }`}
                >
                  <Coins
                    className={`w-4 h-4 ${activeTab === 'points' ? 'text-blue-600' : ''}`}
                  />
                  <span className="hidden sm:inline">积分中心</span>
                </button>

                <button
                  onClick={() => onTabChange('messages')}
                  className={`flex items-center gap-1.5 px-3 md:px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 relative ${
                    activeTab === 'messages'
                      ? 'bg-white text-blue-700 shadow-sm ring-1 ring-black/5'
                      : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200/50'
                  }`}
                >
                  <MessageCircle
                    className={`w-4 h-4 ${activeTab === 'messages' ? 'text-blue-600' : ''}`}
                  />
                  <span className="hidden sm:inline">消息</span>
                  {unreadMessagesCount > 0 && (
                    <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] bg-gradient-to-r from-red-500 to-rose-500 text-white text-[10px] font-bold rounded-full flex items-center justify-center px-1 shadow-sm border border-white">
                      {unreadMessagesCount > 99 ? '99+' : unreadMessagesCount}
                    </span>
                  )}
                </button>

                <button
                  onClick={() => onTabChange('progress')}
                  className={`flex items-center gap-1.5 px-3 md:px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-300 ${
                    activeTab === 'progress'
                      ? 'bg-white text-blue-700 shadow-sm ring-1 ring-black/5'
                      : 'text-gray-500 hover:text-gray-900 hover:bg-gray-200/50'
                  }`}
                >
                  <TrendingUp
                    className={`w-4 h-4 ${activeTab === 'progress' ? 'text-blue-600' : ''}`}
                  />
                  <span className="hidden sm:inline">进度追踪</span>
                </button>
              </div>
            )}

            {userName && (
              <div className="hidden md:flex items-center gap-2 pl-3 pr-1.5 py-1 bg-white border border-gray-200/80 rounded-full shadow-sm ml-2 hover:shadow-md hover:border-blue-200 transition-all duration-300 cursor-default group">
                <span className="text-sm font-semibold text-gray-700 truncate max-w-[120px] pl-1 group-hover:text-blue-700 transition-colors">
                  {userName}
                </span>
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-50 to-indigo-100 border border-blue-200/50 flex items-center justify-center shadow-inner group-hover:shadow-sm transition-all duration-300">
                  <User className="w-4 h-4 text-blue-600" />
                </div>
              </div>
            )}

            {onLogout && (
              <div className="h-6 w-px bg-gray-200 hidden md:block mx-1"></div>
            )}

            {onLogout && (
              <Button
                variant="ghost"
                size="icon"
                onClick={onLogout}
                className="w-9 h-9 text-gray-400 hover:text-rose-600 hover:bg-rose-50 rounded-full transition-all duration-300"
                title="退出登录"
              >
                <LogOut className="w-4 h-4" />
              </Button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}

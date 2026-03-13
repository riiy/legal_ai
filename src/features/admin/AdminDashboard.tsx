import { useState } from 'react';
import { useAdminAuth } from '../../contexts/AdminAuthContext';
import {
  Shield,
  LogOut,
  Users,
  Settings,
  LayoutDashboard,
  Briefcase,
  Scale,
  MessageSquare,
  Menu,
  BrainCircuit,
} from 'lucide-react';
import { AdminSettings } from './AdminSettings';
import { AdminOverview } from './AdminOverview';
import { AdminUserManagement } from './AdminUserManagement';
import { AdminCaseManagement } from './AdminCaseManagement';
import { AdminFeedbackManagement } from './AdminFeedbackManagement';
import { AdminLawyerManagement } from './AdminLawyerManagement';
import { AdminPromptMetrics } from './AdminPromptMetrics';
import {
  Sheet,
  SheetContent,
  SheetTrigger,
  SheetTitle,
  SheetHeader,
  SheetDescription,
} from '../../components/ui/sheet';

export function AdminDashboard() {
  const { admin, logout } = useAdminAuth();
  const [activeTab, setActiveTab] = useState<
    | 'overview'
    | 'users'
    | 'lawyers'
    | 'cases'
    | 'settings'
    | 'feedback'
    | 'prompt-metrics'
  >('overview');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const SidebarContent = () => (
    <div className="space-y-2">
      <button
        onClick={() => {
          setActiveTab('overview');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'overview'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <LayoutDashboard className="w-5 h-5" />
        <span className="font-medium">全站概览</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('users');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'users'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <Users className="w-5 h-5" />
        <span className="font-medium">用户管理</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('lawyers');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'lawyers'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <Scale className="w-5 h-5" />
        <span className="font-medium">律师管理</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('cases');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'cases'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <Briefcase className="w-5 h-5" />
        <span className="font-medium">案件管理</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('feedback');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'feedback'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <MessageSquare className="w-5 h-5" />
        <span className="font-medium">反馈管理</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('settings');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'settings'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <Settings className="w-5 h-5" />
        <span className="font-medium">系统设置</span>
      </button>
      <button
        onClick={() => {
          setActiveTab('prompt-metrics');
          setIsMobileMenuOpen(false);
        }}
        className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
          activeTab === 'prompt-metrics'
            ? 'bg-purple-600 text-white shadow-lg shadow-purple-500/30'
            : 'text-gray-400 hover:text-white hover:bg-white/5'
        }`}
      >
        <BrainCircuit className="w-5 h-5" />
        <span className="font-medium">Prompt 指标</span>
      </button>
    </div>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-white/5 backdrop-blur-xl border-b border-white/10 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 md:px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              {/* Mobile Menu Button */}
              <Sheet open={isMobileMenuOpen} onOpenChange={setIsMobileMenuOpen}>
                <SheetTrigger asChild>
                  <button className="md:hidden p-2 text-gray-400 hover:text-white rounded-lg">
                    <Menu className="w-6 h-6" />
                  </button>
                </SheetTrigger>
                <SheetContent
                  side="left"
                  className="bg-slate-900 border-white/10 text-white w-[280px] p-6 pt-12"
                >
                  <SheetHeader className="mb-8 text-left">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center shadow-lg shadow-purple-500/30">
                        <Shield className="w-6 h-6 text-white" />
                      </div>
                      <div>
                        <SheetTitle className="text-xl font-bold text-white">
                          管理控制台
                        </SheetTitle>
                      </div>
                    </div>
                    <SheetDescription className="text-gray-400 text-xs">
                      AI法律助手后台管理系统
                    </SheetDescription>
                  </SheetHeader>
                  <SidebarContent />
                </SheetContent>
              </Sheet>

              <div className="w-10 h-10 md:w-12 md:h-12 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center shadow-lg shadow-purple-500/30 hidden md:flex">
                <Shield className="w-5 h-5 md:w-6 md:h-6 text-white" />
              </div>
              <div>
                <h1 className="text-lg md:text-xl font-bold text-white hidden md:block">
                  管理控制台
                </h1>
                <h1 className="text-lg font-bold text-white md:hidden">
                  AI法律助手管理
                </h1>
                <p className="text-xs md:text-sm text-gray-400 hidden md:block">
                  律师认证管理
                </p>
              </div>
            </div>
            <div className="flex items-center gap-3 md:gap-4">
              <div className="text-right hidden md:block">
                <p className="text-sm text-white font-medium">{admin?.name}</p>
                <p className="text-xs text-gray-400">{admin?.email}</p>
              </div>
              <button
                onClick={logout}
                className="p-2 text-gray-400 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors"
                title="退出登录"
              >
                <LogOut className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 md:px-6 py-6 md:py-8">
        <div className="flex flex-col md:flex-row gap-8">
          {/* Desktop Sidebar Navigation */}
          <div className="w-64 flex-shrink-0 hidden md:block">
            <SidebarContent />
          </div>

          {/* Content Area */}
          <div className="flex-1 min-w-0">
            {activeTab === 'overview' ? (
              <AdminOverview />
            ) : activeTab === 'users' ? (
              <AdminUserManagement />
            ) : activeTab === 'cases' ? (
              <AdminCaseManagement />
            ) : activeTab === 'feedback' ? (
              <AdminFeedbackManagement />
            ) : activeTab === 'lawyers' ? (
              <AdminLawyerManagement />
            ) : activeTab === 'prompt-metrics' ? (
              <AdminPromptMetrics />
            ) : (
              <AdminSettings />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

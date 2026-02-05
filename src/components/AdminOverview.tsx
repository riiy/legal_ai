import { useEffect } from 'react';
import { Users, Scale, Briefcase, Coins, TrendingUp, ArrowUp, RefreshCw } from 'lucide-react';
import { useAdminStats, AdminStats } from '../hooks/useAdminStats';

interface StatCardProps {
    icon: React.ReactNode;
    title: string;
    value: number;
    newThisWeek: number;
    newThisMonth: number;
    color: string;
}

function StatCard({ icon, title, value, newThisWeek, newThisMonth, color }: StatCardProps) {
    return (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
            <div className="flex items-center gap-4">
                <div className={`w-12 h-12 ${color} rounded-xl flex items-center justify-center`}>
                    {icon}
                </div>
                <div className="flex-1">
                    <p className="text-3xl font-bold text-white">{value.toLocaleString()}</p>
                    <p className="text-sm text-gray-400">{title}</p>
                </div>
            </div>
            <div className="mt-4 pt-4 border-t border-white/10 flex gap-6">
                <div className="flex items-center gap-1 text-sm">
                    <ArrowUp className="w-4 h-4 text-green-400" />
                    <span className="text-white font-medium">{newThisWeek}</span>
                    <span className="text-gray-500">本周</span>
                </div>
                <div className="flex items-center gap-1 text-sm">
                    <TrendingUp className="w-4 h-4 text-blue-400" />
                    <span className="text-white font-medium">{newThisMonth}</span>
                    <span className="text-gray-500">本月</span>
                </div>
            </div>
        </div>
    );
}

interface PointsCardProps {
    stats: AdminStats['points'];
}

function PointsCard({ stats }: PointsCardProps) {
    return (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
            <div className="flex items-center gap-4 mb-4">
                <div className="w-12 h-12 bg-amber-500/20 rounded-xl flex items-center justify-center">
                    <Coins className="w-6 h-6 text-amber-400" />
                </div>
                <div>
                    <p className="text-lg font-bold text-white">积分流通</p>
                    <p className="text-sm text-gray-400">Points Circulation</p>
                </div>
            </div>
            <div className="grid grid-cols-3 gap-4">
                <div className="text-center p-3 bg-green-500/10 rounded-lg">
                    <p className="text-xl font-bold text-green-400">{stats.total_issued.toLocaleString()}</p>
                    <p className="text-xs text-gray-400">累计发放</p>
                </div>
                <div className="text-center p-3 bg-red-500/10 rounded-lg">
                    <p className="text-xl font-bold text-red-400">{stats.total_spent.toLocaleString()}</p>
                    <p className="text-xs text-gray-400">累计消耗</p>
                </div>
                <div className="text-center p-3 bg-purple-500/10 rounded-lg">
                    <p className="text-xl font-bold text-purple-400">{stats.circulating.toLocaleString()}</p>
                    <p className="text-xs text-gray-400">当前流通</p>
                </div>
            </div>
        </div>
    );
}

interface CaseStatusCardProps {
    stats: AdminStats['cases'];
}

function CaseStatusCard({ stats }: CaseStatusCardProps) {
    const total = stats.total || 1;
    const draftPercent = Math.round((stats.draft / total) * 100);
    const analyzingPercent = Math.round((stats.analyzing / total) * 100);
    const completedPercent = Math.round((stats.completed / total) * 100);

    return (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
            <div className="flex items-center gap-4 mb-4">
                <div className="w-12 h-12 bg-indigo-500/20 rounded-xl flex items-center justify-center">
                    <Briefcase className="w-6 h-6 text-indigo-400" />
                </div>
                <div>
                    <p className="text-lg font-bold text-white">案件状态分布</p>
                    <p className="text-sm text-gray-400">共 {stats.total} 件</p>
                </div>
            </div>
            {/* Progress Bar */}
            <div className="h-3 bg-white/10 rounded-full overflow-hidden flex mb-4">
                <div className="bg-yellow-500 h-full" style={{ width: `${draftPercent}%` }} />
                <div className="bg-blue-500 h-full" style={{ width: `${analyzingPercent}%` }} />
                <div className="bg-green-500 h-full" style={{ width: `${completedPercent}%` }} />
            </div>
            <div className="flex justify-between text-sm">
                <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-yellow-500"></span>
                    <span className="text-gray-400">草稿</span>
                    <span className="text-white font-medium">{stats.draft}</span>
                </div>
                <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-blue-500"></span>
                    <span className="text-gray-400">分析中</span>
                    <span className="text-white font-medium">{stats.analyzing}</span>
                </div>
                <div className="flex items-center gap-2">
                    <span className="w-3 h-3 rounded-full bg-green-500"></span>
                    <span className="text-gray-400">已完成</span>
                    <span className="text-white font-medium">{stats.completed}</span>
                </div>
            </div>
        </div>
    );
}

interface LawyerVerificationCardProps {
    stats: AdminStats['lawyers'];
}

function LawyerVerificationCard({ stats }: LawyerVerificationCardProps) {
    const verifiedPercent = stats.total > 0 ? Math.round((stats.verified / stats.total) * 100) : 0;

    return (
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
            <div className="flex items-center gap-4 mb-4">
                <div className="w-12 h-12 bg-cyan-500/20 rounded-xl flex items-center justify-center">
                    <Scale className="w-6 h-6 text-cyan-400" />
                </div>
                <div>
                    <p className="text-lg font-bold text-white">律师认证状态</p>
                    <p className="text-sm text-gray-400">共 {stats.total} 人</p>
                </div>
            </div>
            <div className="relative pt-2">
                <div className="flex items-center justify-center">
                    <div className="relative w-32 h-32">
                        <svg className="w-full h-full transform -rotate-90">
                            <circle
                                className="text-white/10"
                                strokeWidth="10"
                                stroke="currentColor"
                                fill="transparent"
                                r="56"
                                cx="64"
                                cy="64"
                            />
                            <circle
                                className="text-green-500"
                                strokeWidth="10"
                                strokeDasharray={`${verifiedPercent * 3.52} 352`}
                                strokeLinecap="round"
                                stroke="currentColor"
                                fill="transparent"
                                r="56"
                                cx="64"
                                cy="64"
                            />
                        </svg>
                        <div className="absolute inset-0 flex items-center justify-center">
                            <span className="text-2xl font-bold text-white">{verifiedPercent}%</span>
                        </div>
                    </div>
                </div>
                <div className="flex justify-center gap-8 mt-4">
                    <div className="text-center">
                        <p className="text-lg font-bold text-green-400">{stats.verified}</p>
                        <p className="text-xs text-gray-400">已认证</p>
                    </div>
                    <div className="text-center">
                        <p className="text-lg font-bold text-yellow-400">{stats.unverified}</p>
                        <p className="text-xs text-gray-400">待认证</p>
                    </div>
                </div>
            </div>
        </div>
    );
}

export function AdminOverview() {
    const { stats, isLoading, fetchStats } = useAdminStats();

    useEffect(() => {
        fetchStats();
    }, [fetchStats]);

    if (isLoading && !stats) {
        return (
            <div className="flex items-center justify-center py-20">
                <RefreshCw className="w-8 h-8 text-purple-400 animate-spin" />
            </div>
        );
    }

    if (!stats) {
        return (
            <div className="text-center py-20">
                <p className="text-gray-400">无法加载统计数据</p>
                <button onClick={fetchStats} className="mt-4 text-purple-400 hover:text-purple-300">
                    点击重试
                </button>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-white">全站概览</h2>
                    <p className="text-gray-400">监控用户、律师增长、案件量及积分流通情况</p>
                </div>
                <button
                    onClick={fetchStats}
                    disabled={isLoading}
                    className="p-2.5 bg-white/5 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                >
                    <RefreshCw className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`} />
                </button>
            </div>

            {/* Main Stats */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <StatCard
                    icon={<Users className="w-6 h-6 text-blue-400" />}
                    title="用户总数"
                    value={stats.users.total}
                    newThisWeek={stats.users.new_week}
                    newThisMonth={stats.users.new_month}
                    color="bg-blue-500/20"
                />
                <StatCard
                    icon={<Scale className="w-6 h-6 text-cyan-400" />}
                    title="律师总数"
                    value={stats.lawyers.total}
                    newThisWeek={stats.lawyers.new_week}
                    newThisMonth={stats.lawyers.new_month}
                    color="bg-cyan-500/20"
                />
                <StatCard
                    icon={<Briefcase className="w-6 h-6 text-indigo-400" />}
                    title="案件总数"
                    value={stats.cases.total}
                    newThisWeek={stats.cases.new_week}
                    newThisMonth={stats.cases.new_month}
                    color="bg-indigo-500/20"
                />
            </div>

            {/* Detailed Stats */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <PointsCard stats={stats.points} />
                <CaseStatusCard stats={stats.cases} />
                <LawyerVerificationCard stats={stats.lawyers} />
            </div>
        </div>
    );
}

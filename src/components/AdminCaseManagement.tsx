import { useState, useEffect, useCallback } from 'react';
import { Search, RefreshCw, Briefcase, ChevronLeft, ChevronRight, Eye, XCircle, Clock, CheckCircle, FileText, Coins, User } from 'lucide-react';
import { useAdminCases, AdminCase } from '../hooks/useAdminCases';

function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
    });
}

function getStatusLabel(status: string) {
    switch (status) {
        case 'draft': return { label: '草稿', color: 'bg-yellow-500/20 text-yellow-400' };
        case 'analyzing': return { label: '分析中', color: 'bg-blue-500/20 text-blue-400' };
        case 'completed': return { label: '已完成', color: 'bg-green-500/20 text-green-400' };
        default: return { label: status, color: 'bg-gray-500/20 text-gray-400' };
    }
}

export function AdminCaseManagement() {
    const { cases, total, isLoading, fetchCases, updateCaseStatus } = useAdminCases();
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const [statusFilter, setStatusFilter] = useState<string | null>(null);
    const [selectedCase, setSelectedCase] = useState<AdminCase | null>(null);
    const [actionLoading, setActionLoading] = useState<string | null>(null);
    const pageSize = 10;

    const handleFetch = useCallback(() => {
        fetchCases({ page, pageSize, status: statusFilter || undefined, search });
    }, [fetchCases, page, pageSize, statusFilter, search]);

    useEffect(() => {
        handleFetch();
    }, [handleFetch]);

    const handleStatusUpdate = async (caseId: string, newStatus: string) => {
        setActionLoading(caseId);
        const success = await updateCaseStatus(caseId, newStatus);
        if (success && selectedCase?.id === caseId) {
            setSelectedCase(prev => prev ? { ...prev, status: newStatus } : null);
        }
        setActionLoading(null);
    };

    const totalPages = Math.ceil(total / pageSize);

    const caseStats = {
        total,
        draft: cases.filter(c => c.status === 'draft').length,
        analyzing: cases.filter(c => c.status === 'analyzing').length,
        completed: cases.filter(c => c.status === 'completed').length,
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h2 className="text-2xl font-bold text-white">案件管理</h2>
                <p className="text-gray-400">查看和管理平台案件状态</p>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-4 gap-4">
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-indigo-500/20 rounded-lg flex items-center justify-center">
                            <Briefcase className="w-5 h-5 text-indigo-400" />
                        </div>
                        <div>
                            <p className="text-xl font-bold text-white">{total}</p>
                            <p className="text-xs text-gray-400">总案件</p>
                        </div>
                    </div>
                </div>
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-yellow-500/20 rounded-lg flex items-center justify-center">
                            <FileText className="w-5 h-5 text-yellow-400" />
                        </div>
                        <div>
                            <p className="text-xl font-bold text-white">{caseStats.draft}</p>
                            <p className="text-xs text-gray-400">草稿</p>
                        </div>
                    </div>
                </div>
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-blue-500/20 rounded-lg flex items-center justify-center">
                            <Clock className="w-5 h-5 text-blue-400" />
                        </div>
                        <div>
                            <p className="text-xl font-bold text-white">{caseStats.analyzing}</p>
                            <p className="text-xs text-gray-400">分析中</p>
                        </div>
                    </div>
                </div>
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-green-500/20 rounded-lg flex items-center justify-center">
                            <CheckCircle className="w-5 h-5 text-green-400" />
                        </div>
                        <div>
                            <p className="text-xl font-bold text-white">{caseStats.completed}</p>
                            <p className="text-xs text-gray-400">已完成</p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Filters */}
            <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
                <div className="flex flex-wrap items-center gap-4">
                    <div className="flex-1 min-w-[200px]">
                        <div className="relative">
                            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
                            <input
                                type="text"
                                value={search}
                                onChange={(e) => {
                                    setSearch(e.target.value);
                                    setPage(1);
                                }}
                                placeholder="搜索用户邮箱..."
                                className="w-full pl-11 pr-4 py-2.5 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                            />
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => { setStatusFilter(null); setPage(1); }}
                            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${statusFilter === null
                                ? 'bg-purple-600 text-white'
                                : 'bg-white/5 text-gray-400 hover:text-white'
                                }`}
                        >
                            全部
                        </button>
                        <button
                            onClick={() => { setStatusFilter('draft'); setPage(1); }}
                            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${statusFilter === 'draft'
                                ? 'bg-yellow-600 text-white'
                                : 'bg-white/5 text-gray-400 hover:text-white'
                                }`}
                        >
                            草稿
                        </button>
                        <button
                            onClick={() => { setStatusFilter('analyzing'); setPage(1); }}
                            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${statusFilter === 'analyzing'
                                ? 'bg-blue-600 text-white'
                                : 'bg-white/5 text-gray-400 hover:text-white'
                                }`}
                        >
                            分析中
                        </button>
                        <button
                            onClick={() => { setStatusFilter('completed'); setPage(1); }}
                            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${statusFilter === 'completed'
                                ? 'bg-green-600 text-white'
                                : 'bg-white/5 text-gray-400 hover:text-white'
                                }`}
                        >
                            已完成
                        </button>
                    </div>
                    <button
                        onClick={handleFetch}
                        className="p-2.5 bg-white/5 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                        title="刷新"
                    >
                        <RefreshCw className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            {/* Case List */}
            <div className="bg-white/5 backdrop-blur-xl rounded-xl border border-white/10 overflow-hidden">
                {isLoading ? (
                    <div className="flex items-center justify-center py-20">
                        <RefreshCw className="w-8 h-8 text-purple-400 animate-spin" />
                    </div>
                ) : cases.length === 0 ? (
                    <div className="text-center py-20">
                        <Briefcase className="w-12 h-12 text-gray-600 mx-auto mb-4" />
                        <p className="text-gray-400">暂无案件数据</p>
                    </div>
                ) : (
                    <>
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-white/10">
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">案件ID</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">用户</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">状态</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">胜率</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">积分消耗</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">创建时间</th>
                                    <th className="px-6 py-4 text-right text-sm font-medium text-gray-400">操作</th>
                                </tr>
                            </thead>
                            <tbody>
                                {cases.map((caseItem) => {
                                    const statusInfo = getStatusLabel(caseItem.status);
                                    return (
                                        <tr key={caseItem.id} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                                            <td className="px-6 py-4">
                                                <span className="text-gray-300 font-mono text-sm">
                                                    {caseItem.id.substring(0, 8)}...
                                                </span>
                                            </td>
                                            <td className="px-6 py-4">
                                                <div>
                                                    <p className="text-white font-medium">{caseItem.userName || '-'}</p>
                                                    <p className="text-sm text-gray-500">{caseItem.userEmail}</p>
                                                </div>
                                            </td>
                                            <td className="px-6 py-4">
                                                <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium ${statusInfo.color}`}>
                                                    {statusInfo.label}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 text-gray-300">
                                                {caseItem.winRate !== null && caseItem.winRate !== undefined
                                                    ? `${caseItem.winRate}%`
                                                    : '-'}
                                            </td>
                                            <td className="px-6 py-4">
                                                <span className="inline-flex items-center gap-1 text-amber-400">
                                                    <Coins className="w-4 h-4" />
                                                    {caseItem.totalPointsCost}
                                                </span>
                                            </td>
                                            <td className="px-6 py-4 text-gray-300 text-sm">
                                                {formatDate(caseItem.createdAt)}
                                            </td>
                                            <td className="px-6 py-4">
                                                <div className="flex items-center justify-end">
                                                    <button
                                                        onClick={() => setSelectedCase(caseItem)}
                                                        className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                                                        title="查看详情"
                                                    >
                                                        <Eye className="w-4 h-4" />
                                                    </button>
                                                </div>
                                            </td>
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>

                        {/* Pagination */}
                        {totalPages > 1 && (
                            <div className="flex items-center justify-between px-6 py-4 border-t border-white/10">
                                <p className="text-sm text-gray-400">
                                    显示 {(page - 1) * pageSize + 1} - {Math.min(page * pageSize, total)} 共 {total} 条
                                </p>
                                <div className="flex items-center gap-2">
                                    <button
                                        onClick={() => setPage(p => Math.max(1, p - 1))}
                                        disabled={page === 1}
                                        className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                                    >
                                        <ChevronLeft className="w-5 h-5" />
                                    </button>
                                    <span className="text-sm text-gray-300">
                                        {page} / {totalPages}
                                    </span>
                                    <button
                                        onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                                        disabled={page === totalPages}
                                        className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                                    >
                                        <ChevronRight className="w-5 h-5" />
                                    </button>
                                </div>
                            </div>
                        )}
                    </>
                )}
            </div>

            {/* Case Detail Modal */}
            {selectedCase && (
                <div
                    className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4"
                    onClick={() => setSelectedCase(null)}
                >
                    <div
                        className="bg-slate-900 rounded-2xl border border-white/10 w-full max-w-lg shadow-2xl"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="p-6 border-b border-white/10">
                            <div className="flex items-center justify-between">
                                <h2 className="text-xl font-bold text-white">案件详情</h2>
                                <button
                                    onClick={() => setSelectedCase(null)}
                                    className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                                >
                                    <XCircle className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                        <div className="p-6 space-y-4">
                            <div className="bg-white/5 rounded-lg p-4">
                                <p className="text-sm text-gray-400 mb-1">案件ID</p>
                                <p className="text-white font-mono text-sm">{selectedCase.id}</p>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div className="bg-white/5 rounded-lg p-4">
                                    <div className="flex items-center gap-2 text-gray-400 mb-1">
                                        <User className="w-4 h-4" />
                                        <span className="text-sm">用户</span>
                                    </div>
                                    <p className="text-white">{selectedCase.userName || '-'}</p>
                                    <p className="text-sm text-gray-500">{selectedCase.userEmail}</p>
                                </div>
                                <div className="bg-white/5 rounded-lg p-4">
                                    <div className="flex items-center gap-2 text-gray-400 mb-1">
                                        <Coins className="w-4 h-4" />
                                        <span className="text-sm">积分消耗</span>
                                    </div>
                                    <p className="text-amber-400 font-bold">{selectedCase.totalPointsCost}</p>
                                </div>
                            </div>

                            <div className="bg-white/5 rounded-lg p-4">
                                <p className="text-sm text-gray-400 mb-2">状态</p>
                                <div className="flex gap-2">
                                    {['draft', 'analyzing', 'completed'].map(status => {
                                        const info = getStatusLabel(status);
                                        const isActive = selectedCase.status === status;
                                        return (
                                            <button
                                                key={status}
                                                onClick={() => handleStatusUpdate(selectedCase.id, status)}
                                                disabled={actionLoading === selectedCase.id}
                                                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${isActive
                                                    ? info.color
                                                    : 'bg-white/5 text-gray-400 hover:bg-white/10'
                                                    } disabled:opacity-50`}
                                            >
                                                {actionLoading === selectedCase.id ? '...' : info.label}
                                            </button>
                                        );
                                    })}
                                </div>
                            </div>

                            {selectedCase.winRate !== null && selectedCase.winRate !== undefined && (
                                <div className="bg-white/5 rounded-lg p-4">
                                    <p className="text-sm text-gray-400 mb-1">胜率预测</p>
                                    <p className="text-2xl font-bold text-green-400">{selectedCase.winRate}%</p>
                                </div>
                            )}

                            <div className="grid grid-cols-2 gap-4">
                                <div className="bg-white/5 rounded-lg p-4">
                                    <p className="text-sm text-gray-400 mb-1">创建时间</p>
                                    <p className="text-white text-sm">{formatDate(selectedCase.createdAt)}</p>
                                </div>
                                <div className="bg-white/5 rounded-lg p-4">
                                    <p className="text-sm text-gray-400 mb-1">更新时间</p>
                                    <p className="text-white text-sm">{formatDate(selectedCase.updatedAt)}</p>
                                </div>
                            </div>
                        </div>
                        <div className="p-6 border-t border-white/10">
                            <button
                                onClick={() => setSelectedCase(null)}
                                className="w-full py-2.5 bg-white/10 text-white hover:bg-white/20 rounded-lg font-medium transition-colors"
                            >
                                关闭
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

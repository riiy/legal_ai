import { useState, useEffect, useCallback } from 'react';
import { Search, RefreshCw, Users, ChevronLeft, ChevronRight, Mail, CheckCircle, XCircle, Eye, Briefcase } from 'lucide-react';
import { useAdminUsers, AdminUser } from '../../hooks/useAdminUsers';

function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
    });
}

export function AdminUserManagement() {
    const { users, total, isLoading, fetchUsers } = useAdminUsers();
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const [selectedUser, setSelectedUser] = useState<AdminUser | null>(null);
    const pageSize = 10;

    const handleFetch = useCallback(() => {
        fetchUsers({ page, pageSize, search });
    }, [fetchUsers, page, pageSize, search]);

    useEffect(() => {
        handleFetch();
    }, [handleFetch]);

    const totalPages = Math.ceil(total / pageSize);

    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h2 className="text-2xl font-bold text-white">用户管理</h2>
                <p className="text-gray-400">查看和管理平台用户账户</p>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-2 gap-6">
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-blue-500/20 rounded-lg flex items-center justify-center">
                            <Users className="w-5 h-5 text-blue-400" />
                        </div>
                        <div>
                            <p className="text-2xl font-bold text-white">{total}</p>
                            <p className="text-sm text-gray-400">用户总数</p>
                        </div>
                    </div>
                </div>
                <div className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-green-500/20 rounded-lg flex items-center justify-center">
                            <CheckCircle className="w-5 h-5 text-green-400" />
                        </div>
                        <div>
                            <p className="text-2xl font-bold text-white">
                                {users.filter(u => u.isEmailVerified).length}
                            </p>
                            <p className="text-sm text-gray-400">已验证邮箱</p>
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
                                placeholder="搜索姓名或邮箱..."
                                className="w-full pl-11 pr-4 py-2.5 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                            />
                        </div>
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

            {/* User List */}
            <div className="bg-white/5 backdrop-blur-xl rounded-xl border border-white/10 overflow-hidden">
                {isLoading ? (
                    <div className="flex items-center justify-center py-20">
                        <RefreshCw className="w-8 h-8 text-purple-400 animate-spin" />
                    </div>
                ) : users.length === 0 ? (
                    <div className="text-center py-20">
                        <Users className="w-12 h-12 text-gray-600 mx-auto mb-4" />
                        <p className="text-gray-400">暂无用户数据</p>
                    </div>
                ) : (
                    <>
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-white/10">
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">用户</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">邮箱状态</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">案件数</th>
                                    <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">注册时间</th>
                                    <th className="px-6 py-4 text-right text-sm font-medium text-gray-400">操作</th>
                                </tr>
                            </thead>
                            <tbody>
                                {users.map((user) => (
                                    <tr key={user.id} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                                        <td className="px-6 py-4">
                                            <div>
                                                <p className="text-white font-medium">{user.name}</p>
                                                <p className="text-sm text-gray-500">{user.email}</p>
                                            </div>
                                        </td>
                                        <td className="px-6 py-4">
                                            {user.isEmailVerified ? (
                                                <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-green-500/20 text-green-400 rounded-full text-xs font-medium">
                                                    <CheckCircle className="w-3 h-3" />
                                                    已验证
                                                </span>
                                            ) : (
                                                <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-yellow-500/20 text-yellow-400 rounded-full text-xs font-medium">
                                                    <XCircle className="w-3 h-3" />
                                                    未验证
                                                </span>
                                            )}
                                        </td>
                                        <td className="px-6 py-4">
                                            <span className="inline-flex items-center gap-1 text-gray-300">
                                                <Briefcase className="w-4 h-4 text-gray-500" />
                                                {user.caseCount}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 text-gray-300">
                                            {formatDate(user.createdAt)}
                                        </td>
                                        <td className="px-6 py-4">
                                            <div className="flex items-center justify-end">
                                                <button
                                                    onClick={() => setSelectedUser(user)}
                                                    className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                                                    title="查看详情"
                                                >
                                                    <Eye className="w-4 h-4" />
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                ))}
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

            {/* User Detail Modal */}
            {selectedUser && (
                <div
                    className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4"
                    onClick={() => setSelectedUser(null)}
                >
                    <div
                        className="bg-slate-900 rounded-2xl border border-white/10 w-full max-w-md shadow-2xl"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="p-6 border-b border-white/10">
                            <div className="flex items-center justify-between">
                                <h2 className="text-xl font-bold text-white">用户详情</h2>
                                <button
                                    onClick={() => setSelectedUser(null)}
                                    className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                                >
                                    <XCircle className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                        <div className="p-6 space-y-4">
                            <div className="flex items-center gap-4">
                                <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-full flex items-center justify-center text-white text-2xl font-bold">
                                    {selectedUser.name.charAt(0)}
                                </div>
                                <div>
                                    <h3 className="text-lg font-semibold text-white">{selectedUser.name}</h3>
                                    <p className="text-gray-400">{selectedUser.email}</p>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <div className="bg-white/5 rounded-lg p-4">
                                    <div className="flex items-center gap-2 text-gray-400 mb-1">
                                        <Mail className="w-4 h-4" />
                                        <span className="text-sm">邮箱状态</span>
                                    </div>
                                    <p className={selectedUser.isEmailVerified ? 'text-green-400' : 'text-yellow-400'}>
                                        {selectedUser.isEmailVerified ? '已验证' : '未验证'}
                                    </p>
                                </div>
                                <div className="bg-white/5 rounded-lg p-4">
                                    <div className="flex items-center gap-2 text-gray-400 mb-1">
                                        <Briefcase className="w-4 h-4" />
                                        <span className="text-sm">案件数</span>
                                    </div>
                                    <p className="text-white">{selectedUser.caseCount}</p>
                                </div>
                            </div>

                            <div className="bg-white/5 rounded-lg p-4">
                                <p className="text-sm text-gray-400 mb-1">注册时间</p>
                                <p className="text-white">{formatDate(selectedUser.createdAt)}</p>
                            </div>
                        </div>
                        <div className="p-6 border-t border-white/10">
                            <button
                                onClick={() => setSelectedUser(null)}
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

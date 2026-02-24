import { useState, useEffect, useCallback } from 'react';
import {
  Search,
  RefreshCw,
  Users,
  CheckCircle,
  XCircle,
  ChevronLeft,
  ChevronRight,
  Eye,
  Building2,
  Phone,
  BadgeCheck,
  X,
} from 'lucide-react';
import { useAdminLawyers, Lawyer } from '../../hooks/useAdminLawyers';
import { useAdminStats } from '../../hooks/useAdminStats';

export function AdminLawyerManagement() {
  const {
    lawyers,
    total,
    isLoading,
    actionLoading,
    fetchLawyers,
    verifyLawyer,
  } = useAdminLawyers();
  const { data: globalStats, refetch: fetchStats } = useAdminStats();

  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);
  const [search, setSearch] = useState('');
  const [verifiedFilter, setVerifiedFilter] = useState<boolean | null>(null);
  const [selectedLawyer, setSelectedLawyer] = useState<Lawyer | null>(null);

  const handleFetch = useCallback(() => {
    fetchLawyers({ page, pageSize, search, verified: verifiedFilter });
    fetchStats();
  }, [fetchLawyers, fetchStats, page, pageSize, search, verifiedFilter]);

  useEffect(() => {
    handleFetch();
  }, [handleFetch]);

  const handleVerify = async (lawyerId: string, verify: boolean) => {
    const success = await verifyLawyer(lawyerId, verify);
    if (success) {
      // Update selected lawyer if open
      if (selectedLawyer?.id === lawyerId) {
        setSelectedLawyer(prev =>
          prev ? { ...prev, verified: verify } : null,
        );
      }
      // Stats will be updated on next fetch or we could optimistically update
      // For now, let's re-fetch stats to keep counts accurate
      fetchStats();
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white">律师管理</h2>
        <p className="text-gray-400">查看和管理平台注册律师及认证状态</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6">
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 md:p-6 border border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-500/20 rounded-lg flex items-center justify-center">
              <Users className="w-5 h-5 text-blue-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">
                {globalStats?.lawyers.total || 0}
              </p>
              <p className="text-sm text-gray-400">总律师数</p>
            </div>
          </div>
        </div>
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 md:p-6 border border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-green-500/20 rounded-lg flex items-center justify-center">
              <CheckCircle className="w-5 h-5 text-green-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">
                {globalStats?.lawyers.verified || 0}
              </p>
              <p className="text-sm text-gray-400">已认证</p>
            </div>
          </div>
        </div>
        <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 md:p-6 border border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-yellow-500/20 rounded-lg flex items-center justify-center">
              <XCircle className="w-5 h-5 text-yellow-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">
                {globalStats?.lawyers.unverified || 0}
              </p>
              <p className="text-sm text-gray-400">待认证</p>
            </div>
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white/5 backdrop-blur-xl rounded-xl p-4 md:p-6 border border-white/10">
        <div className="flex flex-col md:flex-row items-stretch md:items-center gap-4">
          <div className="flex-1 min-w-[200px]">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500" />
              <input
                type="text"
                value={search}
                onChange={e => {
                  setSearch(e.target.value);
                  setPage(1);
                }}
                placeholder="搜索姓名、邮箱或律所..."
                className="w-full pl-11 pr-4 py-2.5 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
          </div>
          <div className="flex items-center gap-2 overflow-x-auto pb-1 md:pb-0">
            <button
              onClick={() => {
                setVerifiedFilter(null);
                setPage(1);
              }}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap ${
                verifiedFilter === null
                  ? 'bg-purple-600 text-white'
                  : 'bg-white/5 text-gray-400 hover:text-white'
              }`}
            >
              全部
            </button>
            <button
              onClick={() => {
                setVerifiedFilter(true);
                setPage(1);
              }}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap ${
                verifiedFilter === true
                  ? 'bg-green-600 text-white'
                  : 'bg-white/5 text-gray-400 hover:text-white'
              }`}
            >
              已认证
            </button>
            <button
              onClick={() => {
                setVerifiedFilter(false);
                setPage(1);
              }}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap ${
                verifiedFilter === false
                  ? 'bg-yellow-600 text-white'
                  : 'bg-white/5 text-gray-400 hover:text-white'
              }`}
            >
              待认证
            </button>
          </div>
          <button
            onClick={handleFetch}
            className="p-2.5 bg-white/5 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors hidden md:block"
            title="刷新"
          >
            <RefreshCw
              className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`}
            />
          </button>
        </div>
      </div>

      {/* Lawyer List */}
      <div className="bg-white/5 backdrop-blur-xl rounded-xl border border-white/10 overflow-hidden">
        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <RefreshCw className="w-8 h-8 text-purple-400 animate-spin" />
          </div>
        ) : lawyers.length === 0 ? (
          <div className="text-center py-20">
            <Users className="w-12 h-12 text-gray-600 mx-auto mb-4" />
            <p className="text-gray-400">暂无律师数据</p>
          </div>
        ) : (
          <>
            {/* Mobile Card View */}
            <div className="md:hidden divide-y divide-white/10">
              {lawyers.map(lawyer => (
                <div key={lawyer.id} className="p-4 space-y-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-white font-medium">{lawyer.name}</h3>
                      <p className="text-sm text-gray-400">{lawyer.lawFirm}</p>
                    </div>
                    {lawyer.verified ? (
                      <span className="inline-flex items-center gap-1 px-2 py-1 bg-green-500/20 text-green-400 rounded-lg text-xs font-medium">
                        <CheckCircle className="w-3 h-3" />
                        已认证
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 px-2 py-1 bg-yellow-500/20 text-yellow-400 rounded-lg text-xs font-medium">
                        <XCircle className="w-3 h-3" />
                        待认证
                      </span>
                    )}
                  </div>
                  <div className="text-sm text-gray-500 font-mono">
                    {lawyer.licenseNumber}
                  </div>
                  <div className="flex items-center gap-2 pt-2">
                    <button
                      onClick={() => setSelectedLawyer(lawyer)}
                      className="flex-1 py-2 bg-white/5 text-gray-300 hover:text-white hover:bg-white/10 rounded-lg text-sm font-medium transition-colors"
                    >
                      查看详情
                    </button>
                    {lawyer.verified ? (
                      <button
                        onClick={() => handleVerify(lawyer.id, false)}
                        disabled={actionLoading === lawyer.id}
                        className="flex-1 py-2 bg-red-500/20 text-red-400 hover:bg-red-500/30 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                      >
                        {actionLoading === lawyer.id ? '...' : '撤销'}
                      </button>
                    ) : (
                      <button
                        onClick={() => handleVerify(lawyer.id, true)}
                        disabled={actionLoading === lawyer.id}
                        className="flex-1 py-2 bg-green-500/20 text-green-400 hover:bg-green-500/30 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                      >
                        {actionLoading === lawyer.id ? '...' : '认证'}
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>

            {/* Desktop Table View */}
            <table className="w-full hidden md:table">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">
                    律师
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">
                    律所
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">
                    执业证号
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">
                    状态
                  </th>
                  <th className="px-6 py-4 text-right text-sm font-medium text-gray-400">
                    操作
                  </th>
                </tr>
              </thead>
              <tbody>
                {lawyers.map(lawyer => (
                  <tr
                    key={lawyer.id}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors"
                  >
                    <td className="px-6 py-4">
                      <div>
                        <p className="text-white font-medium">{lawyer.name}</p>
                        <p className="text-sm text-gray-500">{lawyer.email}</p>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-gray-300">
                      {lawyer.lawFirm}
                    </td>
                    <td className="px-6 py-4 text-gray-300 font-mono text-sm">
                      {lawyer.licenseNumber}
                    </td>
                    <td className="px-6 py-4">
                      {lawyer.verified ? (
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-green-500/20 text-green-400 rounded-full text-xs font-medium">
                          <CheckCircle className="w-3 h-3" />
                          已认证
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-yellow-500/20 text-yellow-400 rounded-full text-xs font-medium">
                          <XCircle className="w-3 h-3" />
                          待认证
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-end gap-2">
                        <button
                          onClick={() => setSelectedLawyer(lawyer)}
                          className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                          title="查看详情"
                        >
                          <Eye className="w-4 h-4" />
                        </button>
                        {lawyer.verified ? (
                          <button
                            onClick={() => handleVerify(lawyer.id, false)}
                            disabled={actionLoading === lawyer.id}
                            className="px-3 py-1.5 bg-red-500/20 text-red-400 hover:bg-red-500/30 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                          >
                            {actionLoading === lawyer.id
                              ? '处理中...'
                              : '撤销认证'}
                          </button>
                        ) : (
                          <button
                            onClick={() => handleVerify(lawyer.id, true)}
                            disabled={actionLoading === lawyer.id}
                            className="px-3 py-1.5 bg-green-500/20 text-green-400 hover:bg-green-500/30 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
                          >
                            {actionLoading === lawyer.id
                              ? '处理中...'
                              : '通过认证'}
                          </button>
                        )}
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
                  显示 {(page - 1) * pageSize + 1} -{' '}
                  {Math.min(page * pageSize, total)} 共 {total} 条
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

      {/* Lawyer Detail Modal */}
      {selectedLawyer && (
        <div
          className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4"
          onClick={() => setSelectedLawyer(null)}
        >
          <div
            className="bg-slate-900 rounded-2xl border border-white/10 w-full max-w-lg shadow-2xl"
            onClick={e => e.stopPropagation()}
          >
            <div className="p-6 border-b border-white/10">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold text-white">律师详情</h2>
                <button
                  onClick={() => setSelectedLawyer(null)}
                  className="p-2 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>
            <div className="p-6 space-y-4">
              <div className="flex items-center gap-4">
                <div className="w-16 h-16 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center text-white text-2xl font-bold">
                  {selectedLawyer.name.charAt(0)}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="text-lg font-semibold text-white">
                      {selectedLawyer.name}
                    </h3>
                    {selectedLawyer.verified && (
                      <BadgeCheck className="w-5 h-5 text-green-400" />
                    )}
                  </div>
                  <p className="text-gray-400">{selectedLawyer.email}</p>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="flex items-center gap-2 text-gray-400 mb-1">
                    <Building2 className="w-4 h-4" />
                    <span className="text-sm">律所</span>
                  </div>
                  <p className="text-white">{selectedLawyer.lawFirm}</p>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="flex items-center gap-2 text-gray-400 mb-1">
                    <Phone className="w-4 h-4" />
                    <span className="text-sm">电话</span>
                  </div>
                  <p className="text-white">{selectedLawyer.phone}</p>
                </div>
              </div>

              <div className="bg-white/5 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-1">执业证号</p>
                <p className="text-white font-mono">
                  {selectedLawyer.licenseNumber}
                </p>
              </div>

              <div className="bg-white/5 rounded-lg p-4">
                <p className="text-sm text-gray-400 mb-2">专业领域</p>
                <div className="flex flex-wrap gap-2">
                  {selectedLawyer.specialties.map((s, i) => (
                    <span
                      key={i}
                      className="px-3 py-1 bg-purple-500/20 text-purple-300 rounded-full text-sm"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              {selectedLawyer.location && (
                <div className="bg-white/5 rounded-lg p-4">
                  <p className="text-sm text-gray-400 mb-1">执业地点</p>
                  <p className="text-white">{selectedLawyer.location}</p>
                </div>
              )}
            </div>
            <div className="p-6 border-t border-white/10 flex gap-3">
              {selectedLawyer.verified ? (
                <button
                  onClick={() => handleVerify(selectedLawyer.id, false)}
                  disabled={actionLoading === selectedLawyer.id}
                  className="flex-1 py-2.5 bg-red-500/20 text-red-400 hover:bg-red-500/30 rounded-lg font-medium transition-colors disabled:opacity-50"
                >
                  {actionLoading === selectedLawyer.id
                    ? '处理中...'
                    : '撤销认证'}
                </button>
              ) : (
                <button
                  onClick={() => handleVerify(selectedLawyer.id, true)}
                  disabled={actionLoading === selectedLawyer.id}
                  className="flex-1 py-2.5 bg-green-500/20 text-green-400 hover:bg-green-500/30 rounded-lg font-medium transition-colors disabled:opacity-50"
                >
                  {actionLoading === selectedLawyer.id
                    ? '处理中...'
                    : '通过认证'}
                </button>
              )}
              <button
                onClick={() => setSelectedLawyer(null)}
                className="flex-1 py-2.5 bg-white/10 text-white hover:bg-white/20 rounded-lg font-medium transition-colors"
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

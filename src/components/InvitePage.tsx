import { useState, useEffect } from 'react';
import { usePoints, InvitationCode } from '../hooks/usePoints';
import { Copy, Plus, Users, Briefcase } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';

export function InvitePage() {
    const { invitations, createInvitation, loading, refreshData } = usePoints();
    const { user } = useAuth();
    const { lawyer } = useLawyerAuth();
    const [copyFeedback, setCopyFeedback] = useState<string | null>(null);

    // Is current user a lawyer?
    const isLawyer = !!lawyer;

    useEffect(() => {
        refreshData();
    }, [refreshData]);

    const handleCreate = async (type: 'user' | 'lawyer') => {
        try {
            await createInvitation(type);
        } catch (err) {
            alert('生成失败');
        }
    };

    const copyToClipboard = (code: string) => {
        navigator.clipboard.writeText(code);
        setCopyFeedback(code);
        setTimeout(() => setCopyFeedback(null), 2000);
    };

    return (
        <div className="max-w-4xl mx-auto p-6 space-y-8">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">邀请好友</h2>
                <p className="text-gray-600 mb-6">
                    邀请新用户注册可获得 50 积分，邀请新律师注册可获得 200 积分。
                </p>

                <div className="flex gap-4 mb-8">
                    <button
                        onClick={() => handleCreate('user')}
                        disabled={loading}
                        className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                    >
                        <Users className="h-4 w-4" />
                        <span>生成用户邀请码</span>
                    </button>

                    <button
                        onClick={() => handleCreate('lawyer')}
                        disabled={loading}
                        className="flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50"
                    >
                        <Briefcase className="h-4 w-4" />
                        <span>生成律师邀请码</span>
                    </button>
                </div>

                <div className="space-y-4">
                    <h3 className="font-semibold text-gray-700">我的邀请码</h3>

                    {invitations.length === 0 ? (
                        <p className="text-gray-500 py-4">暂无邀请码，点击上方按钮生成。</p>
                    ) : (
                        <div className="grid gap-4 md:grid-cols-2">
                            {invitations.map((invite) => (
                                <div key={invite.code} className="border rounded-lg p-4 flex justify-between items-center bg-gray-50">
                                    <div>
                                        <div className="flex items-center space-x-2 mb-1">
                                            <span className="font-mono text-lg font-bold text-gray-800">{invite.code}</span>
                                            <span className={`text-xs px-2 py-0.5 rounded-full ${invite.invitee_type === 'lawyer' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'
                                                }`}>
                                                {invite.invitee_type === 'lawyer' ? '律师' : '用户'}
                                            </span>
                                        </div>
                                        <p className={`text-sm ${invite.status === 'used' ? 'text-green-600' : 'text-gray-500'}`}>
                                            {invite.status === 'pending' ? '等待使用' : '已使用'}
                                            {invite.status === 'used' && <span className="ml-1">(+{invite.points_awarded}分)</span>}
                                        </p>
                                    </div>

                                    {invite.status === 'pending' && (
                                        <button
                                            onClick={() => copyToClipboard(invite.code)}
                                            className="p-2 text-gray-500 hover:text-blue-600 transition-colors"
                                            title="复制邀请码"
                                        >
                                            {copyFeedback === invite.code ? (
                                                <span className="text-xs text-green-600 font-medium">已复制</span>
                                            ) : (
                                                <Copy className="h-5 w-5" />
                                            )}
                                        </button>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

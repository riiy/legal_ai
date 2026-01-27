import { useState, useEffect } from 'react';
import { usePoints } from '../hooks/usePoints';
import { Copy, Users } from 'lucide-react';

export function InvitePage() {
    const { invitations, createInvitation, loading, refreshData } = usePoints();
    const [copyFeedback, setCopyFeedback] = useState<string | null>(null);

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
        <div className="space-y-8">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">邀请好友</h2>
                <p className="text-gray-600 mb-6">
                    邀请新用户注册可获得 50 积分，邀请新律师注册可获得 200 积分。
                    <br />
                    您的邀请码永久有效，可重复使用。
                </p>

                <div className="flex flex-wrap gap-4 mb-8">
                    <button
                        onClick={() => handleCreate('user')}
                        disabled={loading}
                        className="flex items-center gap-2 px-5 py-3 bg-blue-600 text-white rounded-xl font-medium shadow-md hover:bg-blue-700 hover:shadow-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Users className="h-5 w-5" />
                        <span>获取/生成邀请码</span>
                    </button>
                    {/* Lawyer button is redundant if the code is the same, but kept for context if user wants to think about it differently, 
                        though the code is likely the same. We can simplify interface or keep both. 
                        Let's keep both as they might trigger the "creation" if not exists. */}
                </div>

                <div className="space-y-4">
                    <h3 className="font-semibold text-gray-700">我的邀请码</h3>

                    {invitations.length === 0 ? (
                        <p className="text-gray-500 py-4">暂无邀请码，点击上方按钮获取。</p>
                    ) : (
                        <div className="grid gap-4 md:grid-cols-1">
                            {/* Display the first invitation code as the primary one since they are reusable */}
                            {invitations.slice(0, 1).map((invite) => {
                                const inviteLink = `${window.location.protocol}//${window.location.host}/?invitation_code=${invite.code}`;
                                return (
                                    <div key={invite.code} className="border rounded-lg p-6 bg-gray-50 space-y-4">
                                        <div className="flex justify-between items-center">
                                            <div>
                                                <div className="flex items-center space-x-2 mb-1">
                                                    <span className="font-mono text-2xl font-bold text-gray-800 tracking-wider">{invite.code}</span>
                                                </div>
                                                <p className="text-sm text-green-600 font-medium">
                                                    永久有效 • 可重复使用
                                                </p>
                                            </div>
                                            <button
                                                onClick={() => copyToClipboard(invite.code)}
                                                className="px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 flex items-center gap-2 transition-colors"
                                            >
                                                <Copy className="h-4 w-4" />
                                                <span>复制邀请码</span>
                                            </button>
                                        </div>

                                        <div className="pt-4 border-t border-gray-200">
                                            <label className="block text-sm font-medium text-gray-700 mb-2">邀请链接</label>
                                            <div className="flex gap-2">
                                                <input
                                                    type="text"
                                                    readOnly
                                                    value={inviteLink}
                                                    className="flex-1 px-3 py-2 bg-white border border-gray-300 rounded-lg text-sm text-gray-600 focus:outline-none"
                                                />
                                                <button
                                                    onClick={() => copyToClipboard(inviteLink)}
                                                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium text-sm transition-colors min-w-[100px]"
                                                >
                                                    {copyFeedback === inviteLink ? '已复制' : '复制链接'}
                                                </button>
                                            </div>
                                            <p className="text-xs text-gray-500 mt-2">
                                                提示：发送此链接给好友，点击注册将自动填写您的邀请码。
                                            </p>
                                        </div>
                                    </div>
                                )
                            })}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

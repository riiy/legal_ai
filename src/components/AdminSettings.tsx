import { useState, useEffect } from 'react';
import { useAdminSettings, SystemSetting } from '../hooks/useAdminSettings';
import { Settings, Save, RotateCcw, History, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';

export function AdminSettings() {
    const { settings, logs, isLoading, error, fetchSettings, updateSettings, fetchLogs } = useAdminSettings();
    const [editValues, setEditValues] = useState<Record<string, any>>({});
    const [showLogs, setShowLogs] = useState(false);
    const [successMessage, setSuccessMessage] = useState<string | null>(null);

    useEffect(() => {
        fetchSettings();
    }, [fetchSettings]);

    useEffect(() => {
        if (settings.length > 0) {
            const initialValues: Record<string, any> = {};
            settings.forEach(s => {
                initialValues[s.key] = s.value;
            });
            setEditValues(initialValues);
        }
    }, [settings]);

    const handleInputChange = (key: string, value: string) => {
        setEditValues(prev => ({ ...prev, [key]: value }));
    };

    const handleSave = async () => {
        try {
            const updates = Object.entries(editValues).map(([key, value]) => {
                const setting = settings.find(s => s.key === key);
                let castedValue: any = value;
                if (setting?.type === 'int') castedValue = parseInt(value);
                else if (setting?.type === 'float') castedValue = parseFloat(value);
                else if (setting?.type === 'bool') castedValue = value === 'true' || value === true;
                
                return { key, value: castedValue };
            });

            await updateSettings(updates);
            setSuccessMessage('设置已成功保存');
            setTimeout(() => setSuccessMessage(null), 3000);
        } catch (err) {
            console.error('Failed to save settings:', err);
        }
    };

    const handleToggleLogs = () => {
        if (!showLogs) fetchLogs();
        setShowLogs(!showLogs);
    };

    if (isLoading && settings.length === 0) {
        return (
            <div className="flex items-center justify-center py-20">
                <Loader2 className="w-8 h-8 text-purple-400 animate-spin" />
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-purple-500/20 rounded-lg flex items-center justify-center">
                        <Settings className="w-5 h-5 text-purple-400" />
                    </div>
                    <div>
                        <h2 className="text-xl font-bold text-white">系统设置</h2>
                        <p className="text-sm text-gray-400">配置积分奖励与消耗规则</p>
                    </div>
                </div>
                <div className="flex items-center gap-3">
                    <button
                        onClick={handleToggleLogs}
                        className="flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 text-gray-300 rounded-lg transition-colors border border-white/10"
                    >
                        <History className="w-4 h-4" />
                        {showLogs ? '隐藏日志' : '查看日志'}
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={isLoading}
                        className="flex items-center gap-2 px-6 py-2 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 text-white rounded-lg font-medium transition-all shadow-lg shadow-purple-500/20 disabled:opacity-50"
                    >
                        {isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
                        保存更改
                    </button>
                </div>
            </div>

            {error && (
                <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-xl flex items-center gap-3">
                    <AlertCircle className="w-5 h-5 flex-shrink-0" />
                    <p className="text-sm">{error}</p>
                </div>
            )}

            {successMessage && (
                <div className="bg-green-500/10 border border-green-500/20 text-green-400 p-4 rounded-xl flex items-center gap-3">
                    <CheckCircle2 className="w-5 h-5 flex-shrink-0" />
                    <p className="text-sm">{successMessage}</p>
                </div>
            )}

            {showLogs ? (
                <div className="bg-white/5 backdrop-blur-xl rounded-xl border border-white/10 overflow-hidden">
                    <table className="w-full">
                        <thead>
                            <tr className="border-b border-white/10">
                                <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">时间</th>
                                <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">设置项</th>
                                <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">旧值</th>
                                <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">新值</th>
                                <th className="px-6 py-4 text-left text-sm font-medium text-gray-400">操作人</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-white/5">
                            {logs.map((log) => (
                                <tr key={log.id} className="hover:bg-white/5 transition-colors">
                                    <td className="px-6 py-4 text-sm text-gray-300">
                                        {new Date(log.created_at).toLocaleString('zh-CN')}
                                    </td>
                                    <td className="px-6 py-4 text-sm font-medium text-white">{log.key}</td>
                                    <td className="px-6 py-4 text-sm text-gray-500 line-through">{log.old_value}</td>
                                    <td className="px-6 py-4 text-sm text-green-400">{log.new_value}</td>
                                    <td className="px-6 py-4 text-sm text-gray-400">{log.admin_id || '系统'}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {settings.map((setting) => (
                        <div key={setting.key} className="bg-white/5 backdrop-blur-xl rounded-xl p-6 border border-white/10 hover:border-white/20 transition-all group">
                            <div className="flex flex-col gap-4">
                                <div className="flex items-center justify-between">
                                    <label className="text-sm font-medium text-gray-300">{setting.key}</label>
                                    <span className="text-[10px] uppercase tracking-wider px-2 py-0.5 bg-white/10 text-gray-500 rounded font-mono">
                                        {setting.type}
                                    </span>
                                </div>
                                <div className="relative">
                                    <input
                                        type={setting.type === 'int' || setting.type === 'float' ? 'number' : 'text'}
                                        value={editValues[setting.key] ?? ''}
                                        onChange={(e) => handleInputChange(setting.key, e.target.value)}
                                        className="w-full bg-black/20 border border-white/10 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all group-hover:border-white/20"
                                    />
                                </div>
                                {setting.description && (
                                    <p className="text-xs text-gray-500 italic">{setting.description}</p>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

import { useState } from 'react';
import { CalendarCheck, Check } from 'lucide-react';
import { usePoints } from '../../hooks/usePoints';

export function DailyCheckin() {
    const { dailyCheckin } = usePoints();
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');
    const [success, setSuccess] = useState(false);

    const handleCheckin = async () => {
        setLoading(true);
        setMessage('');
        try {
            const result = await dailyCheckin();
            setMessage(result.message);
            setSuccess(result.success || result.today_checked);
        } catch (err: any) {
            setMessage(err.message || '打卡失败');
            setSuccess(false);
        } finally {
            setLoading(false);
            // Clear message after 3 seconds
            setTimeout(() => setMessage(''), 3000);
        }
    };

    return (
        <div className="bg-white rounded-lg shadow p-4">
            <div className="flex flex-col items-center text-center space-y-3">
                <h3 className="font-semibold text-gray-900">每日打卡</h3>
                <p className="text-sm text-gray-500">
                    每天打卡可获得 10 积分
                </p>

                <button
                    onClick={handleCheckin}
                    disabled={loading}
                    className={`w-full py-4 px-4 rounded-xl flex items-center justify-center gap-2 font-medium transition-all duration-200 ${success
                        ? 'bg-green-100 text-green-700 border-2 border-green-300 cursor-default'
                        : 'bg-indigo-600 text-white shadow-md hover:bg-indigo-700 hover:shadow-lg'
                        } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                    {loading ? (
                        <span className="animate-pulse">处理中...</span>
                    ) : success ? (
                        <>
                            <Check className="h-5 w-5" />
                            <span>今日已打卡</span>
                        </>
                    ) : (
                        <>
                            <CalendarCheck className="h-5 w-5" />
                            <span>立即打卡</span>
                        </>
                    )}
                </button>

                {message && (
                    <p className={`text-xs ${success ? 'text-green-600' : 'text-red-500'}`}>
                        {message}
                    </p>
                )}
            </div>
        </div>
    );
}

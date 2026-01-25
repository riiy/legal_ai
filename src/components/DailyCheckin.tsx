import { useState } from 'react';
import { CalendarCheck, Check } from 'lucide-react';
import { usePoints } from '../hooks/usePoints';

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
                    className={`w-full py-2 px-4 rounded-md flex items-center justify-center space-x-2 transition-colors ${success
                            ? 'bg-green-100 text-green-700 cursor-default'
                            : 'bg-blue-600 text-white hover:bg-blue-700'
                        }`}
                >
                    {loading ? (
                        <span className="animate-pulse">处理中...</span>
                    ) : success ? (
                        <>
                            <Check className="h-4 w-4" />
                            <span>已打卡</span>
                        </>
                    ) : (
                        <>
                            <CalendarCheck className="h-4 w-4" />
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

import { useState } from 'react';
import { usePoints } from '../../hooks/usePoints';
import { CreditCard, Wallet } from 'lucide-react';

const PRESET_AMOUNTS = [10, 50, 100, 200, 500];

export function LawyerRecharge() {
    const { recharge, balance } = usePoints();
    const [amount, setAmount] = useState<number>(10);
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<{ success: boolean; message: string } | null>(null);

    const handleRecharge = async () => {
        if (amount < 10) {
            setResult({ success: false, message: '最低充值 10 元' });
            return;
        }

        setLoading(true);
        setResult(null);
        try {
            const data = await recharge(amount);
            setResult({
                success: true,
                message: `充值成功！获得 ${data.points_added} 积分`
            });
        } catch (err: any) {
            setResult({
                success: false,
                message: err.message || '充值失败'
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex items-center space-x-3 mb-6">
                    <Wallet className="h-6 w-6 text-purple-600" />
                    <h2 className="text-xl font-bold text-gray-900">积分充值</h2>
                </div>

                <div className="bg-gray-50 rounded-lg p-4 mb-8 flex justify-between items-center">
                    <div>
                        <p className="text-sm text-gray-500">当前余额</p>
                        <p className="text-2xl font-bold text-gray-900">{balance} 积分</p>
                    </div>
                    <div className="text-right">
                        <p className="text-sm text-gray-500">兑换比例</p>
                        <p className="font-medium text-purple-600">1 元 = 100 积分</p>
                    </div>
                </div>

                <div className="space-y-6">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-3">
                            选择充值金额 (元)
                        </label>
                        <div className="grid grid-cols-3 sm:grid-cols-5 gap-3">
                            {PRESET_AMOUNTS.map((val) => (
                                <button
                                    key={val}
                                    onClick={() => setAmount(val)}
                                    className={`py-2.5 px-4 rounded-xl text-sm font-semibold transition-all duration-200 ${amount === val
                                        ? 'bg-indigo-600 text-white shadow-md'
                                        : 'bg-gray-100 text-gray-700 hover:bg-indigo-100 hover:text-indigo-700'
                                        }`}
                                >
                                    ¥{val}
                                </button>
                            ))}
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            自定义金额
                        </label>
                        <div className="relative rounded-md shadow-sm max-w-xs">
                            <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3">
                                <span className="text-gray-500 sm:text-sm">¥</span>
                            </div>
                            <input
                                type="number"
                                min="10"
                                value={amount}
                                onChange={(e: React.ChangeEvent<HTMLInputElement>) => setAmount(parseInt(e.target.value) || 0)}
                                className="block w-full rounded-md border-gray-300 pl-7 pr-12 focus:border-purple-500 focus:ring-purple-500 sm:text-sm py-2 border"
                            />
                            <div className="pointer-events-none absolute inset-y-0 right-0 flex items-center pr-3">
                                <span className="text-gray-500 sm:text-sm">CNY</span>
                            </div>
                        </div>
                        <p className="mt-1 text-xs text-gray-500">最低充值 10 元</p>
                    </div>

                    <div className="pt-4 border-t border-gray-100">
                        <div className="flex justify-between items-center mb-4">
                            <span className="text-gray-600">预计获得</span>
                            <span className="text-xl font-bold text-purple-600">
                                {amount * 100} 积分
                            </span>
                        </div>

                        <button
                            onClick={handleRecharge}
                            disabled={loading || amount < 10}
                            className="w-full flex justify-center items-center gap-2 py-4 px-4 rounded-xl font-semibold text-white bg-indigo-600 hover:bg-indigo-700 shadow-md hover:shadow-lg transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <CreditCard className="h-5 w-5" />
                            <span>{loading ? '处理中...' : `确认支付 ¥${amount}`}</span>
                        </button>

                        {result && (
                            <p className={`mt-3 text-center text-sm ${result.success ? 'text-green-600' : 'text-red-500'
                                }`}>
                                {result.message}
                            </p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

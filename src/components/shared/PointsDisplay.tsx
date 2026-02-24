import { Coins, RotateCw } from 'lucide-react';
import { usePoints } from '../../hooks/usePoints';

export function PointsDisplay() {
    const { balance, loading, refreshData } = usePoints();

    return (
        <div className="bg-white rounded-lg shadow p-4 flex items-center justify-between">
            <div className="flex items-center space-x-3">
                <div className="p-2 bg-yellow-100 rounded-full">
                    <Coins className="h-6 w-6 text-yellow-600" />
                </div>
                <div>
                    <p className="text-sm text-gray-500">当前积分</p>
                    <p className="text-2xl font-bold text-gray-900">{balance}</p>
                </div>
            </div>
            <button
                onClick={refreshData}
                disabled={loading}
                className="p-2 text-gray-400 hover:text-gray-600 rounded-full hover:bg-gray-100 transition-colors"
            >
                <RotateCw className={`h-5 w-5 ${loading ? 'animate-spin' : ''}`} />
            </button>
        </div>
    );
}

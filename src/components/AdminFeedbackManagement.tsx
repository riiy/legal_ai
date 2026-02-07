import { useState, useEffect, useCallback } from 'react';
import { useAdminAuth } from '../contexts/AdminAuthContext';
import { API_BASE } from '../utils/api';
import { Star, RefreshCw, CheckCircle, Archive, User } from 'lucide-react';
import { toast } from 'sonner';
import { cn } from './ui/utils';
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "./ui/select"

interface Feedback {
    id: string;
    content: string;
    rating: number;
    status: 'new' | 'read' | 'archived';
    created_at: string;
    user_id?: string;
    lawyer_id?: string;
}

interface FeedbackListResponse {
    items: Feedback[];
    total: number;
    page: number;
    page_size: number;
}

export function AdminFeedbackManagement() {
    const { session } = useAdminAuth();
    const [feedbacks, setFeedbacks] = useState<Feedback[]>([]);
    const [total, setTotal] = useState(0);
    const [page, setPage] = useState(1);
    const [pageSize] = useState(10);
    const [statusFilter, setStatusFilter] = useState<string>('all');
    const [ratingFilter, setRatingFilter] = useState<string>('all');
    const [isLoading, setIsLoading] = useState(true);
    const [actionLoading, setActionLoading] = useState<string | null>(null);

    const fetchFeedbacks = useCallback(async () => {
        if (!session?.access_token) return;

        setIsLoading(true);
        try {
            const params = new URLSearchParams();
            params.append('page', page.toString());
            params.append('page_size', pageSize.toString());
            if (statusFilter && statusFilter !== 'all') params.append('status', statusFilter);
            if (ratingFilter && ratingFilter !== 'all') params.append('rating', ratingFilter);

            const response = await fetch(`${API_BASE}/api/feedback/admin?${params}`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) throw new Error('Failed to fetch feedback');

            const data: FeedbackListResponse = await response.json();
            setFeedbacks(data.items);
            setTotal(data.total);
        } catch (error) {
            console.error('Failed to fetch feedback:', error);
            toast.error('Failed to load feedback');
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token, page, pageSize, statusFilter, ratingFilter]);

    useEffect(() => {
        fetchFeedbacks();
    }, [fetchFeedbacks]);

    const handleStatusUpdate = async (id: string, newStatus: string) => {
        if (!session?.access_token) return;

        setActionLoading(id);
        try {
            const response = await fetch(`${API_BASE}/api/feedback/${id}/status`, {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${session.access_token}`,
                },
                body: JSON.stringify({ status: newStatus }),
            });

            if (!response.ok) throw new Error('Failed to update status');

            setFeedbacks(prev => prev.map(f =>
                f.id === id ? { ...f, status: newStatus as any } : f
            ));
            toast.success('Status updated');
        } catch (error) {
            console.error('Failed to update status:', error);
            toast.error('Failed to update status');
        } finally {
            setActionLoading(null);
        }
    };

    const StatusBadge = ({ status }: { status: string }) => {
        const styles = {
            new: 'bg-blue-500/20 text-blue-400',
            read: 'bg-green-500/20 text-green-400',
            archived: 'bg-gray-500/20 text-gray-400'
        };
        const config = styles[status as keyof typeof styles] || styles.new;

        return (
            <span className={`px-2.5 py-1 rounded-full text-xs font-medium uppercase ${config}`}>
                {status}
            </span>
        );
    };

    const totalPages = Math.ceil(total / pageSize);

    return (
        <div className="space-y-6">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <h2 className="text-2xl font-bold text-white">Feedback Management</h2>
                <div className="flex flex-col md:flex-row items-stretch md:items-center gap-4">
                    <Select value={statusFilter} onValueChange={(val) => { setStatusFilter(val); setPage(1); }}>
                        <SelectTrigger className="w-full md:w-[180px] bg-white/5 border-white/10 text-white">
                            <SelectValue placeholder="Filter by Status" />
                        </SelectTrigger>
                        <SelectContent className="bg-black border-white/10 text-white">
                            <SelectItem value="all">All Status</SelectItem>
                            <SelectItem value="new">New</SelectItem>
                            <SelectItem value="read">Read</SelectItem>
                            <SelectItem value="archived">Archived</SelectItem>
                        </SelectContent>
                    </Select>

                    <Select value={ratingFilter} onValueChange={(val) => { setRatingFilter(val); setPage(1); }}>
                        <SelectTrigger className="w-full md:w-[180px] bg-white/5 border-white/10 text-white">
                            <SelectValue placeholder="Filter by Rating" />
                        </SelectTrigger>
                        <SelectContent className="bg-black border-white/10 text-white">
                            <SelectItem value="all">All Ratings</SelectItem>
                            <SelectItem value="5">5 Stars</SelectItem>
                            <SelectItem value="4">4 Stars</SelectItem>
                            <SelectItem value="3">3 Stars</SelectItem>
                            <SelectItem value="2">2 Stars</SelectItem>
                            <SelectItem value="1">1 Star</SelectItem>
                        </SelectContent>
                    </Select>

                    <button
                        onClick={fetchFeedbacks}
                        className="p-2.5 bg-white/5 text-gray-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors flex items-center justify-center"
                        title="Refresh"
                    >
                        <RefreshCw className={`w-5 h-5 ${isLoading ? 'animate-spin' : ''}`} />
                    </button>
                </div>
            </div>

            <div className="grid gap-4">
                {isLoading && feedbacks.length === 0 ? (
                    <div className="text-center py-20 text-gray-400">Loading...</div>
                ) : feedbacks.length === 0 ? (
                    <div className="text-center py-20 bg-white/5 rounded-xl border border-white/10 text-gray-400">
                        No feedback found.
                    </div>
                ) : (
                    feedbacks.map((feedback) => (
                        <div key={feedback.id} className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-xl p-6 transition-all hover:bg-white/[0.07]">
                            <div className="flex justify-between items-start gap-4">
                                <div className="space-y-2 flex-1">
                                    <div className="flex items-center gap-2">
                                        <div className="flex">
                                            {[...Array(5)].map((_, i) => (
                                                <Star
                                                    key={i}
                                                    className={cn(
                                                        "w-4 h-4",
                                                        i < feedback.rating ? "fill-yellow-400 text-yellow-400" : "text-gray-600"
                                                    )}
                                                />
                                            ))}
                                        </div>
                                        <StatusBadge status={feedback.status} />
                                        <span className="text-xs text-gray-500">
                                            {new Date(feedback.created_at).toLocaleString()}
                                        </span>
                                    </div>
                                    <p className="text-gray-200 whitespace-pre-wrap">{feedback.content}</p>
                                    <div className="flex items-center gap-4 text-sm text-gray-500">
                                        {feedback.user_id && (
                                            <span className="flex items-center gap-1">
                                                <User className="w-3 h-3" /> User: {feedback.user_id}
                                            </span>
                                        )}
                                        {feedback.lawyer_id && (
                                            <span className="flex items-center gap-1">
                                                <User className="w-3 h-3" /> Lawyer: {feedback.lawyer_id}
                                            </span>
                                        )}
                                    </div>
                                </div>

                                <div className="flex items-center gap-2">
                                    {feedback.status !== 'read' && (
                                        <button
                                            onClick={() => handleStatusUpdate(feedback.id, 'read')}
                                            disabled={!!actionLoading}
                                            className="p-2 text-gray-400 hover:text-green-400 hover:bg-green-500/10 rounded-lg transition-colors"
                                            title="Mark as Read"
                                        >
                                            <CheckCircle className="w-5 h-5" />
                                        </button>
                                    )}
                                    {feedback.status !== 'archived' && (
                                        <button
                                            onClick={() => handleStatusUpdate(feedback.id, 'archived')}
                                            disabled={!!actionLoading}
                                            className="p-2 text-gray-400 hover:text-yellow-400 hover:bg-yellow-500/10 rounded-lg transition-colors"
                                            title="Archive"
                                        >
                                            <Archive className="w-5 h-5" />
                                        </button>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))
                )}
            </div>

            {/* Pagination controls could be added here similar to other admin pages if needed */}
            {totalPages > 1 && (
                <div className="flex justify-center gap-2 mt-6">
                    <div className="bg-white/5 rounded-lg p-1 flex items-center">
                        <button
                            onClick={() => setPage(p => Math.max(1, p - 1))}
                            disabled={page === 1}
                            className="px-3 py-1 text-gray-400 disabled:opacity-50 hover:text-white"
                        >
                            Prev
                        </button>
                        <span className="text-gray-400 px-2">{page} / {totalPages}</span>
                        <button
                            onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                            disabled={page === totalPages}
                            className="px-3 py-1 text-gray-400 disabled:opacity-50 hover:text-white"
                        >
                            Next
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}

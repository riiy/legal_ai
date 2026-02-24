import { useState, useMemo } from 'react';
import {
    MessageSquare,
    User,
    Briefcase,
    Send,
    Clock,
    Award,
} from 'lucide-react';
import { CaseComment, useUserCaseComments, useLawyerCaseComments } from '../../hooks/useCaseComments';
import { Skeleton } from '../../components/ui/skeleton';
import { toast } from 'sonner';

interface CaseCommentsProps {
    caseId: string;
    role: 'user' | 'lawyer';
}

/**
 * 案件评论组件
 * 支持用户和律师两种视角
 */
export function CaseComments({ caseId, role }: CaseCommentsProps) {
    const [newComment, setNewComment] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);

    // 根据角色使用不同的 hook
    const userHook = useUserCaseComments(role === 'user' ? caseId : null);
    const lawyerHook = useLawyerCaseComments(role === 'lawyer' ? caseId : null);

    const { comments, isLoading, error, addComment } = role === 'user' ? userHook : lawyerHook;
    const hasCommented = role === 'lawyer' ? lawyerHook.hasCommented : false;

    // 按律师分组评论（用户视角）
    const groupedComments = useMemo(() => {
        if (role !== 'user') return null;

        const groups: { [lawyerId: string]: { lawyerName: string; comments: CaseComment[] } } = {};

        comments.forEach(comment => {
            if (comment.isLawyerComment && comment.lawyerId) {
                if (!groups[comment.lawyerId]) {
                    groups[comment.lawyerId] = {
                        lawyerName: comment.lawyerName || '律师',
                        comments: []
                    };
                }
                groups[comment.lawyerId].comments.push(comment);
            } else if (!comment.isLawyerComment) {
                // 用户回复放在最近的律师分组下
                const lastLawyerId = Object.keys(groups).pop();
                if (lastLawyerId) {
                    groups[lastLawyerId].comments.push(comment);
                }
            }
        });

        return groups;
    }, [comments, role]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!newComment.trim() || isSubmitting) return;

        setIsSubmitting(true);
        try {
            const result = await addComment(newComment.trim());
            setNewComment('');

            // 律师首次评论显示积分奖励
            if (role === 'lawyer' && result && typeof result === 'object' && 'pointsAwarded' in result) {
                const lawyerResult = result as { pointsAwarded: number; isFirstComment: boolean; message: string };
                if (lawyerResult.isFirstComment && lawyerResult.pointsAwarded > 0) {
                    toast.success(`🎉 ${lawyerResult.message}`);
                } else {
                    toast.success('评论已发送');
                }
            } else {
                toast.success('回复已发送');
            }
        } catch (err) {
            toast.error('发送失败，请重试');
        } finally {
            setIsSubmitting(false);
        }
    };

    const formatTime = (dateStr: string) => {
        const date = new Date(dateStr);
        return date.toLocaleString('zh-CN', {
            month: 'numeric',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    if (isLoading) {
        return (
            <div className="space-y-4">
                <Skeleton className="h-20 w-full" />
                <Skeleton className="h-20 w-full" />
            </div>
        );
    }

    if (error) {
        return (
            <div className="text-center py-8 text-red-500">
                <p>加载评论失败: {error}</p>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* 标题和提示 */}
            <div className="flex items-center gap-2 text-lg font-semibold">
                <MessageSquare className="h-5 w-5" />
                <span>专业评论</span>
                {role === 'lawyer' && !hasCommented && (
                    <span className="ml-2 px-2 py-0.5 bg-amber-100 text-amber-700 text-xs rounded-full flex items-center gap-1">
                        <Award className="h-3 w-3" />
                        首次评论可获积分
                    </span>
                )}
            </div>

            {/* 评论列表 */}
            {comments.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                    <MessageSquare className="h-12 w-12 mx-auto mb-2 opacity-50" />
                    <p>暂无评论</p>
                    {role === 'lawyer' && (
                        <p className="text-sm mt-1">发表您的专业意见，帮助用户解决问题</p>
                    )}
                </div>
            ) : role === 'user' && groupedComments ? (
                // 用户视角：按律师分组
                <div className="space-y-6">
                    {Object.entries(groupedComments).map(([lawyerId, group]) => (
                        <div key={lawyerId} className="border rounded-lg overflow-hidden">
                            <div className="bg-gradient-to-r from-indigo-50 to-purple-50 px-4 py-2 flex items-center gap-2">
                                <Briefcase className="h-4 w-4 text-indigo-600" />
                                <span className="font-medium text-indigo-900">{group.lawyerName}</span>
                            </div>
                            <div className="p-4 space-y-4">
                                {group.comments.map(comment => (
                                    <CommentItem key={comment.id} comment={comment} formatTime={formatTime} />
                                ))}
                            </div>
                        </div>
                    ))}
                </div>
            ) : (
                // 律师视角：简单列表
                <div className="space-y-4">
                    {comments.map(comment => (
                        <CommentItem key={comment.id} comment={comment} formatTime={formatTime} />
                    ))}
                </div>
            )}

            {/* 评论输入框 */}
            <form onSubmit={handleSubmit} className="border-t pt-4">
                <div className="flex gap-3">
                    <div className="flex-shrink-0">
                        <div className={`w-10 h-10 rounded-full flex items-center justify-center ${role === 'lawyer'
                                ? 'bg-indigo-100 text-indigo-600'
                                : 'bg-emerald-100 text-emerald-600'
                            }`}>
                            {role === 'lawyer' ? <Briefcase className="h-5 w-5" /> : <User className="h-5 w-5" />}
                        </div>
                    </div>
                    <div className="flex-1">
                        <textarea
                            value={newComment}
                            onChange={(e) => setNewComment(e.target.value)}
                            placeholder={role === 'lawyer' ? '发表您的专业意见...' : '回复律师...'}
                            className="w-full p-3 border rounded-lg resize-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                            rows={3}
                            disabled={isSubmitting}
                        />
                        <div className="flex justify-end mt-2">
                            <button
                                type="submit"
                                disabled={!newComment.trim() || isSubmitting}
                                className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
                            >
                                <Send className="h-4 w-4" />
                                {isSubmitting ? '发送中...' : '发送'}
                            </button>
                        </div>
                    </div>
                </div>
            </form>
        </div>
    );
}

// 单条评论组件
function CommentItem({
    comment,
    formatTime
}: {
    comment: CaseComment;
    formatTime: (date: string) => string;
}) {
    return (
        <div className={`flex gap-3 ${comment.isLawyerComment ? '' : 'pl-8'}`}>
            <div className="flex-shrink-0">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${comment.isLawyerComment
                        ? 'bg-indigo-100 text-indigo-600'
                        : 'bg-emerald-100 text-emerald-600'
                    }`}>
                    {comment.isLawyerComment
                        ? <Briefcase className="h-4 w-4" />
                        : <User className="h-4 w-4" />}
                </div>
            </div>
            <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                    <span className="font-medium text-sm">
                        {comment.isLawyerComment ? (comment.lawyerName || '律师') : '用户'}
                    </span>
                    <span className="text-xs text-gray-400 flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {formatTime(comment.createdAt)}
                    </span>
                </div>
                <p className="text-gray-700 whitespace-pre-wrap break-words">{comment.content}</p>
            </div>
        </div>
    );
}

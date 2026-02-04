import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';
import { API_BASE } from '../utils/api';

// 评论类型
export interface CaseComment {
    id: string;
    caseId: string;
    lawyerId?: string;
    userId?: string;
    lawyerName?: string;
    content: string;
    isLawyerComment: boolean;
    createdAt: string;
}

// 评论列表响应
interface CommentsListResponse {
    comments: CaseComment[];
    hasCommented: boolean;
}

// 律师发表评论响应
interface LawyerCommentResponse {
    comment: CaseComment;
    pointsAwarded: number;
    isFirstComment: boolean;
    message: string;
}

/**
 * 用户视角的案件评论 Hook
 */
export function useUserCaseComments(caseId: string | null) {
    const { session } = useAuth();
    const [comments, setComments] = useState<CaseComment[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchComments = useCallback(async () => {
        if (!session || !caseId) return;

        setIsLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE}/api/cases/${caseId}/comments`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) {
                throw new Error('获取评论失败');
            }

            const data: CommentsListResponse = await response.json();
            setComments(data.comments);
        } catch (err) {
            console.error('Failed to fetch comments:', err);
            setError(err instanceof Error ? err.message : '获取评论失败');
        } finally {
            setIsLoading(false);
        }
    }, [session, caseId]);

    const addComment = async (content: string) => {
        if (!session || !caseId) {
            throw new Error('未登录');
        }

        try {
            const response = await fetch(`${API_BASE}/api/cases/${caseId}/comments`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${session.access_token}`,
                },
                body: JSON.stringify({ content }),
            });

            if (!response.ok) {
                throw new Error('发送回复失败');
            }

            const newComment: CaseComment = await response.json();
            setComments(prev => [...prev, newComment]);
            return newComment;
        } catch (err) {
            console.error('Failed to add comment:', err);
            throw err;
        }
    };

    useEffect(() => {
        if (session && caseId) {
            fetchComments();
        }
    }, [session, caseId, fetchComments]);

    return {
        comments,
        isLoading,
        error,
        fetchComments,
        addComment,
    };
}

/**
 * 律师视角的案件评论 Hook
 */
export function useLawyerCaseComments(caseId: string | null) {
    const { session } = useLawyerAuth();
    const [comments, setComments] = useState<CaseComment[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [hasCommented, setHasCommented] = useState(false);

    const fetchComments = useCallback(async () => {
        if (!session || !caseId) return;

        setIsLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}/comments`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) {
                throw new Error('获取评论失败');
            }

            const data: CommentsListResponse = await response.json();
            setComments(data.comments);
            setHasCommented(data.hasCommented);
        } catch (err) {
            console.error('Failed to fetch comments:', err);
            setError(err instanceof Error ? err.message : '获取评论失败');
        } finally {
            setIsLoading(false);
        }
    }, [session, caseId]);

    const addComment = async (content: string): Promise<LawyerCommentResponse> => {
        if (!session || !caseId) {
            throw new Error('未登录');
        }

        try {
            const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}/comments`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${session.access_token}`,
                },
                body: JSON.stringify({ content }),
            });

            if (!response.ok) {
                throw new Error('发送评论失败');
            }

            const data: LawyerCommentResponse = await response.json();
            setComments(prev => [...prev, data.comment]);
            setHasCommented(true);
            return data;
        } catch (err) {
            console.error('Failed to add comment:', err);
            throw err;
        }
    };

    useEffect(() => {
        if (session && caseId) {
            fetchComments();
        }
    }, [session, caseId, fetchComments]);

    return {
        comments,
        isLoading,
        error,
        hasCommented,
        fetchComments,
        addComment,
    };
}

import { useState, useCallback } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { API_BASE } from '../utils/api';

export interface LegalProvision {
    tkx?: string;
    fgid?: string;
    fgmc?: string;
}

export interface SimilarCase {
    id: string;
    caseNumber: string;
    title: string;
    courtName?: string;
    caseType?: string;
    procedureStage?: string;
    judgmentDate?: string;
    caseCategories: string[];
    keywords: string[];
    similarityScore: number;
    factsSummary?: string;
    courtOpinion?: string;
    judgmentResult?: string;
    legalProvisions: LegalProvision[];
}

export interface SearchOptions {
    limit?: number;
    caseType?: string;
}

export function useSimilarCases() {
    const { session } = useAuth();
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const searchSimilarCases = useCallback(async (query: string, options: SearchOptions = {}) => {
        if (!session?.access_token) return [];
        if (!query || query.length < 5) return [];

        setLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE}/api/legal-cases/search`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${session.access_token}`,
                },
                body: JSON.stringify({
                    query,
                    caseType: options.caseType,
                    limit: options.limit || 5,
                }),
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || 'Failed to search similar cases');
            }

            const data = await response.json();
            return data.cases as SimilarCase[];
        } catch (err) {
            console.error('Search similar cases error:', err);
            setError(err instanceof Error ? err.message : '搜索相似案例失败');
            return [];
        } finally {
            setLoading(false);
        }
    }, [session]);

    const getCaseDetail = useCallback(async (caseId: string) => {
        if (!session?.access_token) return null;

        setLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE}/api/legal-cases/${caseId}`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) {
                throw new Error('Failed to fetch case detail');
            }

            const data = await response.json();
            return data as SimilarCase;
        } catch (err) {
            console.error('Get case detail error:', err);
            setError(err instanceof Error ? err.message : '获取案例详情失败');
            return null;
        } finally {
            setLoading(false);
        }
    }, [session]);

    return {
        searchSimilarCases,
        getCaseDetail,
        loading,
        error,
    };
}

import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';

export interface AdminCase {
    id: string;
    userId: string;
    userEmail?: string;
    userName?: string;
    status: string;
    winRate?: number;
    totalPointsCost: number;
    createdAt: string;
    updatedAt: string;
}

export interface AdminCaseListResponse {
    cases: AdminCase[];
    total: number;
    page: number;
    page_size: number;
}

interface UseAdminCasesParams {
    page?: number;
    pageSize?: number;
    status?: string;
    search?: string;
}

export function useAdminCases() {
    const { session } = useAdminAuth();
    const [cases, setCases] = useState<AdminCase[]>([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchCases = useCallback(async (params: UseAdminCasesParams = {}) => {
        if (!session?.access_token) return;

        const { page = 1, pageSize = 20, status, search } = params;
        setIsLoading(true);
        setError(null);

        try {
            const urlParams = new URLSearchParams();
            urlParams.append('page', page.toString());
            urlParams.append('page_size', pageSize.toString());
            if (status) urlParams.append('status', status);
            if (search) urlParams.append('search', search);

            const response = await fetch(`${API_BASE}/api/admin/cases?${urlParams}`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) throw new Error('Failed to fetch cases');

            const data = await response.json();
            // Map snake_case to camelCase
            const mappedCases: AdminCase[] = data.cases.map((c: Record<string, unknown>) => ({
                id: c.id,
                userId: c.user_id ?? c.userId,
                userEmail: c.user_email ?? c.userEmail,
                userName: c.user_name ?? c.userName,
                status: c.status,
                winRate: c.win_rate ?? c.winRate,
                totalPointsCost: c.total_points_cost ?? c.totalPointsCost ?? 0,
                createdAt: c.created_at ?? c.createdAt,
                updatedAt: c.updated_at ?? c.updatedAt,
            }));

            setCases(mappedCases);
            setTotal(data.total);
            setCurrentPage(data.page);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error');
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token]);

    const updateCaseStatus = useCallback(async (caseId: string, newStatus: string) => {
        if (!session?.access_token) return false;

        try {
            const response = await fetch(`${API_BASE}/api/admin/cases/${caseId}/status`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ status: newStatus }),
            });

            if (!response.ok) throw new Error('Failed to update case status');

            // Update local state
            setCases(prev => prev.map(c =>
                c.id === caseId ? { ...c, status: newStatus } : c
            ));
            return true;
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error');
            return false;
        }
    }, [session?.access_token]);

    return { cases, total, currentPage, isLoading, error, fetchCases, updateCaseStatus };
}

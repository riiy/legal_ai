import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';

export interface UserStats {
    total: number;
    new_week: number;
    new_month: number;
}

export interface LawyerStats {
    total: number;
    verified: number;
    unverified: number;
    new_week: number;
    new_month: number;
}

export interface CaseStats {
    total: number;
    draft: number;
    analyzing: number;
    completed: number;
    new_week: number;
    new_month: number;
}

export interface PointsStats {
    total_issued: number;
    total_spent: number;
    circulating: number;
}

export interface AdminStats {
    users: UserStats;
    lawyers: LawyerStats;
    cases: CaseStats;
    points: PointsStats;
}

export function useAdminStats() {
    const { session } = useAdminAuth();
    const [stats, setStats] = useState<AdminStats | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchStats = useCallback(async () => {
        if (!session?.access_token) return;

        setIsLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/api/admin/stats`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) throw new Error('Failed to fetch stats');

            const data: AdminStats = await response.json();
            setStats(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error');
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token]);

    return { stats, isLoading, error, fetchStats };
}

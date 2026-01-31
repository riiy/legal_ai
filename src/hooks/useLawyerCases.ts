import { useState, useEffect, useCallback } from 'react';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';
import { 
    CaseSummaryForLawyer, 
    CaseDetailForLawyer, 
    CaseAccessStatus, 
    UnlockCaseResponse 
} from '../types/api';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function useLawyerCases() {
    const { session } = useLawyerAuth();
    const [cases, setCases] = useState<CaseSummaryForLawyer[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchCases = useCallback(async () => {
        if (!session) return;
        setIsLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/api/lawyer/cases`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (!response.ok) throw new Error('获取案件列表失败');
            const data = await response.json();
            setCases(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : '获取案件列表失败');
        } finally {
            setIsLoading(false);
        }
    }, [session]);

    const getCaseDetail = async (caseId: string): Promise<CaseDetailForLawyer> => {
        if (!session) throw new Error('未登录');
        const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}`, {
            headers: {
                'Authorization': `Bearer ${session.access_token}`,
            },
        });
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || '获取案件详情失败');
        }
        return await response.json();
    };

    const getAccessStatus = async (caseId: string): Promise<CaseAccessStatus> => {
        if (!session) throw new Error('未登录');
        const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}/access-status`, {
            headers: {
                'Authorization': `Bearer ${session.access_token}`,
            },
        });
        if (!response.ok) throw new Error('获取访问状态失败');
        return await response.json();
    };

    const unlockDetail = async (caseId: string): Promise<UnlockCaseResponse> => {
        if (!session) throw new Error('未登录');
        const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}/unlock-detail`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${session.access_token}`,
            },
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || '解锁失败');
        await fetchCases(); // Refresh list to update unlocked status
        return data;
    };

    const unlockContact = async (caseId: string): Promise<UnlockCaseResponse> => {
        if (!session) throw new Error('未登录');
        const response = await fetch(`${API_BASE}/api/lawyer/cases/${caseId}/unlock-contact`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${session.access_token}`,
            },
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || '解锁失败');
        await fetchCases(); // Refresh list to update unlocked status
        return data;
    };

    useEffect(() => {
        if (session) {
            fetchCases();
        }
    }, [session, fetchCases]);

    return {
        cases,
        isLoading,
        error,
        fetchCases,
        getCaseDetail,
        getAccessStatus,
        unlockDetail,
        unlockContact
    };
}

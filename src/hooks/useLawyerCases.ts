import { useState, useEffect, useCallback } from 'react';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';
import { 
    CaseSummaryForLawyer, 
    CaseDetailForLawyer, 
    CaseAccessStatus, 
    UnlockCaseResponse,
    LawyerLead
} from '../types/api';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function useLawyerCases() {
    const { session } = useLawyerAuth();
    const [cases, setCases] = useState<CaseSummaryForLawyer[]>([]);
    const [leads, setLeads] = useState<LawyerLead[]>([]);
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

    const fetchLeads = useCallback(async () => {
        if (!session) return;
        setIsLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/api/lawyer/leads`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (!response.ok) throw new Error('获取案源列表失败');
            const data = await response.json();
            setLeads(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : '获取案源列表失败');
        } finally {
            setIsLoading(false);
        }
    }, [session]);

    const unlockLead = async (leadId: string): Promise<{ success: boolean; message: string }> => {
        if (!session) throw new Error('未登录');
        const response = await fetch(`${API_BASE}/api/lawyer/leads/${leadId}/unlock`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${session.access_token}`,
            },
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || '解锁失败');
        await fetchLeads(); // Refresh leads list
        await fetchCases(); // Refresh cases as well since it creates access
        return data;
    };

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
            fetchLeads();
        }
    }, [session, fetchCases, fetchLeads]);

    return {
        cases,
        leads,
        isLoading,
        error,
        fetchCases,
        fetchLeads,
        getCaseDetail,
        getAccessStatus,
        unlockDetail,
        unlockContact,
        unlockLead
    };
}

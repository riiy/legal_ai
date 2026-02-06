import { useState, useEffect, useRef } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Case as CaseResponse, CaseListResponse } from '../types/api';
import { API_BASE } from '../utils/api';



export interface CaseData {
  id?: string;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: Array<{ id: string; name: string; type: string; url?: string; file?: File }>;
  evidenceChecklist?: Array<{ item: string; status: 'available' | 'missing' }>;
  winRate?: number | null;
  totalPointsCost?: number;
  analysis?: {
    winRate: number;
    summary: string;
    verdict: string;
    verdictPrediction?: string;
    legalField?: string;
    successJustification?: string[];
  };
  createdAt?: string;
  updatedAt?: string;
  status?: 'draft' | 'completed';
}

export function useCases() {
  const { session } = useAuth();
  const [cases, setCases] = useState<CaseData[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchCases = async () => {
    if (!session) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE}/api/cases`, {
        headers: {
          'Authorization': `Bearer ${session.access_token}`,
        },
      });

      if (!response.ok) {
        throw new Error('获取案件列表失败');
      }

      const data: CaseListResponse = await response.json();
      // Map backend snake_case to frontend camelCase
      const mappedCases: CaseData[] = (data.cases || []).map((c: CaseResponse) => ({
        id: c.id,
        status: c.status as 'draft' | 'completed',
        conversation: c.conversation,
        evidence: c.evidence,
        createdAt: c.created_at,
        updatedAt: c.updated_at,
        evidenceChecklist: c.evidence_checklist,
        winRate: c.win_rate,
        totalPointsCost: c.total_points_cost,
        analysis: c.analysis ? {
          summary: c.analysis.summary,
          winRate: typeof c.analysis.win_rate === 'string'
            ? parseInt(c.analysis.win_rate)
            : (c.analysis.win_rate ?? (typeof (c.analysis as any).winRate === 'string' ? parseInt((c.analysis as any).winRate) : (c.analysis as any).winRate)),
          verdict: c.analysis.verdict_prediction || (c.analysis as any).verdict || (c.analysis as any).verdictPrediction,
          verdictPrediction: c.analysis.verdict_prediction || (c.analysis as any).verdictPrediction, // preserve original field name
          legalField: c.analysis.legal_field || c.analysis.legalField || (c.analysis as any).legalField,
          successJustification: c.analysis.success_justification || (c.analysis as any).successJustification
        } : undefined
      }));
      setCases(mappedCases);
    } catch (err) {
      console.error('Failed to fetch cases:', err);
      setError(err instanceof Error ? err.message : '获取案件列表失败');
    } finally {
      setIsLoading(false);
    }
  };

  const saveCase = async (caseData: CaseData) => {
    if (!session) {
      throw new Error('未登录');
    }

    try {
      // Map frontend camelCase back to backend snake_case
      const backendData = {
        ...caseData,
        evidence_checklist: caseData.evidenceChecklist
      };

      const response = await fetch(`${API_BASE}/api/cases`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${session.access_token}`,
        },
        body: JSON.stringify(backendData),
      });

      if (!response.ok) {
        throw new Error('保存案件失败');
      }

      const data = await response.json();

      // Refresh cases list
      await fetchCases();

      return data.id;
    } catch (err) {
      console.error('Failed to save case:', err);
      throw err;
    }
  };

  const deleteCase = async (caseId: string) => {
    if (!session) {
      throw new Error('未登录');
    }

    try {
      const response = await fetch(`${API_BASE}/api/cases/${caseId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${session.access_token}`,
        },
      });

      if (!response.ok) {
        throw new Error('删除案件失败');
      }

      // Refresh cases list
      await fetchCases();
    } catch (err) {
      console.error('Failed to delete case:', err);
      throw err;
    }
  };

  const contactLawyer = async (caseId: string, lawyerId: string) => {
    if (!session) {
      throw new Error('未登录');
    }

    try {
      const response = await fetch(`${API_BASE}/api/lawyer/leads/create`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({
          case_id: caseId,
          lawyer_id: lawyerId
        }),
      });

      if (!response.ok) {
        throw new Error('提交联系请求失败');
      }

      return await response.json();
    } catch (err) {
      console.error('Failed to contact lawyer:', err);
      throw err;
    }
  };

  const getContactedLawyers = async (caseId: string): Promise<string[]> => {
    if (!session) {
      return [];
    }

    try {
      const response = await fetch(`${API_BASE}/api/lawyer/leads/contacted/${caseId}`, {
        headers: {
          'Authorization': `Bearer ${session.access_token}`,
        },
      });

      if (!response.ok) {
        console.error('Failed to fetch contacted lawyers');
        return [];
      }

      return await response.json();
    } catch (err) {
      console.error('Failed to fetch contacted lawyers:', err);
      return [];
    }
  };

  const lastFetchedToken = useRef<string | null>(null);

  useEffect(() => {
    if (session?.access_token && session.access_token !== lastFetchedToken.current) {
      lastFetchedToken.current = session.access_token;
      fetchCases();
    }
  }, [session]);

  return {
    cases,
    isLoading,
    error,
    fetchCases,
    saveCase,
    deleteCase,
    contactLawyer,
    getContactedLawyers,
  };
}

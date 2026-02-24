import {
  createContext,
  useContext,
  useState,
  useEffect,
  useRef,
  ReactNode,
} from 'react';
import { useAuth } from './AuthContext';
import { Case as CaseResponse, CaseListResponse } from '../types/api';
import { API_BASE } from '../utils/api';
export interface CaseData {
  id?: string;
  title?: string;
  conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
  evidence: Array<{
    id: string;
    name: string;
    type: string;
    url?: string;
    file?: File;
  }>;
  evidenceChecklist?: Array<{ item: string; status: 'available' | 'missing' }>;
  winRate?: number | null;
  totalPointsCost?: number;
  analysis?: {
    title?: string;
    winRate: number;
    summary: string;
    verdict: string;
    detailedVerdict?: string;
    legalField?: string;
    disputeFocus?: string[];
    logicChain?: Array<{ point: string; rule: string; analysis: string }>;
    evidenceEvaluation?: {
      strengths: string[];
      weaknesses: string[];
      successJustification: string[];
    };
    nextSteps?: string[];
    disclaimer?: string;
    // Legacy
    verdictPrediction?: string;
    successJustification?: string[];
    analysis?: string;
  };
  createdAt?: string;
  updatedAt?: string;
  hasComments?: boolean;
  status?: 'draft' | 'analyzed' | 'completed';
}

interface CasesContextType {
  cases: CaseData[];
  isLoading: boolean;
  error: string | null;
  fetchCases: () => Promise<void>;
  saveCase: (caseData: CaseData) => Promise<string>;
  deleteCase: (caseId: string) => Promise<void>;
  updateCaseStatus: (
    caseId: string,
    status: 'draft' | 'completed',
  ) => Promise<void>;
  contactLawyer: (caseId: string, lawyerId: string) => Promise<any>;
  getContactedLawyers: (caseId: string) => Promise<string[]>;
}

const CasesContext = createContext<CasesContextType | undefined>(undefined);

export function CasesProvider({ children }: { children: ReactNode }) {
  const { session } = useAuth();
  const [cases, setCases] = useState<CaseData[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Ref to prevent duplicate initial fetches
  const lastFetchedToken = useRef<string | null>(null);

  const fetchCases = async () => {
    if (!session) return;

    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE}/api/cases`, {
        headers: {
          Authorization: `Bearer ${session.access_token}`,
        },
      });

      if (!response.ok) {
        throw new Error('获取案件列表失败');
      }

      const data: CaseListResponse = await response.json();
      // Map backend snake_case to frontend camelCase
      const mappedCases: CaseData[] = (data.cases || []).map(
        (c: CaseResponse) => ({
          id: c.id,
          title: c.analysis?.title,
          status: c.status as 'draft' | 'completed',
          conversation: c.conversation,
          evidence: c.evidence,
          createdAt: c.created_at,
          updatedAt: c.updated_at,
          evidenceChecklist: c.evidence_checklist,
          winRate: c.win_rate,
          totalPointsCost: c.total_points_cost,
          hasComments: c.has_comments,
          analysis: c.analysis
            ? {
                title: c.analysis.title,
                summary: c.analysis.summary,
                winRate:
                  typeof c.analysis.win_rate === 'string'
                    ? parseInt(c.analysis.win_rate)
                    : (c.analysis.win_rate ?? 0),
                verdict:
                  c.analysis.verdict_forecast ||
                  c.analysis.verdict_prediction ||
                  (c.analysis as any).verdict,
                detailedVerdict:
                  (c.analysis as any).detailed_verdict ||
                  (c.analysis as any).detailedVerdict,
                legalField: c.analysis.legal_field,
                disputeFocus: c.analysis.dispute_focus,
                logicChain: c.analysis.logic_chain,
                evidenceEvaluation: c.analysis.evidence_evaluation
                  ? {
                      strengths: c.analysis.evidence_evaluation.strengths,
                      weaknesses: c.analysis.evidence_evaluation.weaknesses,
                      successJustification:
                        c.analysis.evidence_evaluation.success_justification,
                    }
                  : undefined,
                nextSteps: c.analysis.next_steps,
                disclaimer: c.analysis.disclaimer,
                // Legacy support
                verdictPrediction:
                  c.analysis.verdict_prediction || c.analysis.verdict_forecast,
                successJustification:
                  c.analysis.evidence_evaluation?.success_justification ||
                  c.analysis.success_justification,
                analysis: c.analysis.analysis,
              }
            : undefined,
        }),
      );
      setCases(mappedCases);
    } catch (err) {
      console.error('Failed to fetch cases:', err);
      setError(err instanceof Error ? err.message : '获取案件列表失败');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    // Only fetch if session exists and token has changed
    if (
      session?.access_token &&
      session.access_token !== lastFetchedToken.current
    ) {
      lastFetchedToken.current = session.access_token;
      fetchCases();
    }
    // Logic for clearing when logged out
    if (!session) {
      setCases([]);
      lastFetchedToken.current = null;
    }
  }, [session]);

  const saveCase = async (caseData: CaseData) => {
    if (!session) {
      throw new Error('未登录');
    }

    try {
      // Map frontend camelCase back to backend snake_case
      const backendData = {
        ...caseData,
        evidence_checklist: caseData.evidenceChecklist,
      };

      const response = await fetch(`${API_BASE}/api/cases`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.access_token}`,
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
          Authorization: `Bearer ${session.access_token}`,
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

  const updateCaseStatus = async (
    caseId: string,
    status: 'draft' | 'completed',
  ) => {
    if (!session) {
      throw new Error('未登录');
    }

    const caseToUpdate = cases.find(c => c.id === caseId);
    if (!caseToUpdate) {
      throw new Error('案件不存在');
    }

    try {
      await saveCase({
        ...caseToUpdate,
        status,
      });
    } catch (err) {
      console.error('Failed to update case status:', err);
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
          Authorization: `Bearer ${session.access_token}`,
        },
        body: JSON.stringify({
          case_id: caseId,
          lawyer_id: lawyerId,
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
      const response = await fetch(
        `${API_BASE}/api/lawyer/leads/contacted/${caseId}`,
        {
          headers: {
            Authorization: `Bearer ${session.access_token}`,
          },
        },
      );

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

  return (
    <CasesContext.Provider
      value={{
        cases,
        isLoading,
        error,
        fetchCases,
        saveCase,
        deleteCase,
        updateCaseStatus,
        contactLawyer,
        getContactedLawyers,
      }}
    >
      {children}
    </CasesContext.Provider>
  );
}

export function useCasesContext() {
  const context = useContext(CasesContext);
  if (context === undefined) {
    throw new Error('useCasesContext must be used within a CasesProvider');
  }
  return context;
}

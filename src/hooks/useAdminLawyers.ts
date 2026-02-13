import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';

export interface Lawyer {
  id: string;
  email: string;
  name: string;
  lawFirm: string;
  licenseNumber: string;
  specialties: string[];
  phone: string;
  verified: boolean;
  location?: string;
  createdAt: string;
}

export interface LawyerListResponse {
  lawyers: Lawyer[];
  total: number;
  page: number;
  page_size: number;
}

interface UseAdminLawyersParams {
  page?: number;
  pageSize?: number;
  search?: string;
  verified?: boolean | null;
}

export function useAdminLawyers() {
  const { session } = useAdminAuth();
  const [lawyers, setLawyers] = useState<Lawyer[]>([]);
  const [total, setTotal] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  const fetchLawyers = useCallback(
    async (params: UseAdminLawyersParams = {}) => {
      if (!session?.access_token) return;

      const { page = 1, pageSize = 10, search, verified } = params;
      setIsLoading(true);
      setError(null);

      try {
        const urlParams = new URLSearchParams();
        urlParams.append('page', page.toString());
        urlParams.append('page_size', pageSize.toString());
        if (search) urlParams.append('search', search);
        if (verified !== undefined && verified !== null)
          urlParams.append('verified', verified.toString());

        const response = await fetch(
          `${API_BASE}/api/admin/lawyers?${urlParams}`,
          {
            headers: {
              Authorization: `Bearer ${session.access_token}`,
            },
          },
        );

        if (!response.ok) throw new Error('Failed to fetch lawyers');

        const data: LawyerListResponse = await response.json();

        // Map snake_case to camelCase if necessary (based on existing code in AdminDashboard)
        const mappedLawyers = data.lawyers.map(l => ({
          ...l,
          lawFirm: l.lawFirm || (l as any).law_firm,
          licenseNumber: l.licenseNumber || (l as any).license_number,
        }));

        setLawyers(mappedLawyers);
        setTotal(data.total);
        setCurrentPage(data.page);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        console.error('Failed to fetch lawyers:', err);
      } finally {
        setIsLoading(false);
      }
    },
    [session?.access_token],
  );

  const verifyLawyer = async (lawyerId: string, verify: boolean) => {
    if (!session?.access_token) return false;

    setActionLoading(lawyerId);
    try {
      const endpoint = verify ? 'verify' : 'unverify';
      const response = await fetch(
        `${API_BASE}/api/admin/lawyers/${lawyerId}/${endpoint}`,
        {
          method: 'PUT',
          headers: {
            Authorization: `Bearer ${session.access_token}`,
          },
        },
      );

      if (!response.ok) throw new Error('Failed to update verification');

      // Update local state
      setLawyers(prev =>
        prev.map(l => (l.id === lawyerId ? { ...l, verified: verify } : l)),
      );

      return true;
    } catch (err) {
      console.error('Failed to update verification:', err);
      return false;
    } finally {
      setActionLoading(null);
    }
  };

  return {
    lawyers,
    total,
    currentPage,
    isLoading,
    error,
    actionLoading,
    fetchLawyers,
    verifyLawyer,
  };
}

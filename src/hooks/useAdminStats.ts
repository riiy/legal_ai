import { useQuery } from '@tanstack/react-query';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';
import { AdminStats } from '../types/admin';

export function useAdminStats() {
    const { session } = useAdminAuth();

    return useQuery({
        queryKey: ['adminStats'],
        queryFn: async (): Promise<AdminStats> => {
            const response = await fetch(`${API_BASE}/api/admin/stats`, {
                headers: {
                    'Authorization': `Bearer ${session?.access_token}`,
                },
            });

            if (!response.ok) {
                if (response.status === 401) throw new Error('Unauthorized');
                throw new Error('Failed to fetch stats');
            }

            return response.json();
        },
        enabled: !!session?.access_token,
    });
}

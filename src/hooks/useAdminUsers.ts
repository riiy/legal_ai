import { useState, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { useAdminAuth } from '../contexts/AdminAuthContext';

export interface AdminUser {
    id: string;
    email: string;
    name: string;
    isEmailVerified: boolean;
    createdAt: string;
    updatedAt?: string;
    caseCount: number;
}

export interface AdminUserListResponse {
    users: AdminUser[];
    total: number;
    page: number;
    page_size: number;
}

interface UseAdminUsersParams {
    page?: number;
    pageSize?: number;
    search?: string;
}

export function useAdminUsers() {
    const { session } = useAdminAuth();
    const [users, setUsers] = useState<AdminUser[]>([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchUsers = useCallback(async (params: UseAdminUsersParams = {}) => {
        if (!session?.access_token) return;

        const { page = 1, pageSize = 20, search } = params;
        setIsLoading(true);
        setError(null);

        try {
            const urlParams = new URLSearchParams();
            urlParams.append('page', page.toString());
            urlParams.append('page_size', pageSize.toString());
            if (search) urlParams.append('search', search);

            const response = await fetch(`${API_BASE}/api/admin/users?${urlParams}`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });

            if (!response.ok) throw new Error('Failed to fetch users');

            const data = await response.json();
            // Map snake_case to camelCase
            const mappedUsers: AdminUser[] = data.users.map((u: Record<string, unknown>) => ({
                id: u.id,
                email: u.email,
                name: u.name,
                isEmailVerified: u.is_email_verified ?? u.isEmailVerified,
                createdAt: u.created_at ?? u.createdAt,
                updatedAt: u.updated_at ?? u.updatedAt,
                caseCount: u.case_count ?? u.caseCount ?? 0,
            }));

            setUsers(mappedUsers);
            setTotal(data.total);
            setCurrentPage(data.page);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Unknown error');
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token]);

    return { users, total, currentPage, isLoading, error, fetchUsers };
}

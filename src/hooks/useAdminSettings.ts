import { useState, useCallback } from 'react';
import { useAdminAuth } from '../contexts/AdminAuthContext';

export interface SystemSetting {
    key: string;
    value: any;
    type: string;
    description: string | null;
    is_active: boolean;
    created_at: string;
    updated_at: string;
}

export interface SystemSettingLog {
    id: string;
    admin_id: string | null;
    key: string;
    old_value: string | null;
    new_value: string | null;
    created_at: string;
}

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function useAdminSettings() {
    const { session } = useAdminAuth();
    const [settings, setSettings] = useState<SystemSetting[]>([]);
    const [logs, setLogs] = useState<SystemSettingLog[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fetchSettings = useCallback(async () => {
        if (!session?.access_token) return;
        setIsLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/api/admin/settings`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (!response.ok) throw new Error('Failed to fetch settings');
            const data = await response.json();
            setSettings(data);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token]);

    const updateSettings = async (updates: { key: string, value: any, description?: string }[]) => {
        if (!session?.access_token) return;
        setIsLoading(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE}/api/admin/settings`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${session.access_token}`,
                },
                body: JSON.stringify({ settings: updates }),
            });
            if (!response.ok) throw new Error('Failed to update settings');
            const data = await response.json();
            setSettings(data);
            return data;
        } catch (err: any) {
            setError(err.message);
            throw err;
        } finally {
            setIsLoading(false);
        }
    };

    const fetchLogs = useCallback(async (limit = 100, offset = 0) => {
        if (!session?.access_token) return;
        setIsLoading(true);
        setError(null);
        try {
            const params = new URLSearchParams({ limit: limit.toString(), offset: offset.toString() });
            const response = await fetch(`${API_BASE}/api/admin/settings/logs?${params}`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (!response.ok) throw new Error('Failed to fetch logs');
            const data = await response.json();
            setLogs(data);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setIsLoading(false);
        }
    }, [session?.access_token]);

    return {
        settings,
        logs,
        isLoading,
        error,
        fetchSettings,
        updateSettings,
        fetchLogs
    };
}

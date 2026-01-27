import { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useLawyerAuth } from '../contexts/LawyerAuthContext';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export interface PointAccount {
    balance: number;
    total_earned: number;
    total_spent: number;
}

export interface Transaction {
    id: string;
    amount: number;
    balance_after: number;
    transaction_type: string;
    reference_id?: string;
    description: string;
    created_at: string;
}

export interface InvitationCode {
    code: string;
    invitee_type: string;
    status: string;
    points_awarded: number;
    created_at: string;
}

export function usePoints() {
    const { session: userSession } = useAuth();
    const { lawyer, session: lawyerSession } = useLawyerAuth();
    const [balance, setBalance] = useState<number>(0);
    const [transactions, setTransactions] = useState<Transaction[]>([]);
    const [invitations, setInvitations] = useState<InvitationCode[]>([]);
    const [loading, setLoading] = useState(false);
    const [error] = useState<string | null>(null);

    const isLawyer = !!lawyer;
    const session = isLawyer ? lawyerSession : userSession;
    const role = isLawyer ? 'lawyer' : 'user';

    const fetchBalance = useCallback(async () => {
        if (!session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/${role}/balance`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (response.ok) {
                const data = await response.json();
                setBalance(data.balance);
            }
        } catch (err) {
            console.error('Failed to fetch balance:', err);
        }
    }, [role, session]);

    const fetchTransactions = useCallback(async () => {
        if (!session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/${role}/transactions?limit=20`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (response.ok) {
                const data = await response.json();
                setTransactions(data.transactions);
            }
        } catch (err) {
            console.error('Failed to fetch transactions:', err);
        }
    }, [role, session]);

    const fetchInvitations = useCallback(async () => {
        if (!session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/${role}/invitations`, {
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            if (response.ok) {
                const data = await response.json();
                setInvitations(data.codes);
            }
        } catch (err) {
            console.error('Failed to fetch invitations:', err);
        }
    }, [role, session]);

    const refreshData = useCallback(() => {
        setLoading(true);
        Promise.all([fetchBalance(), fetchTransactions(), fetchInvitations()])
            .finally(() => setLoading(false));
    }, [fetchBalance, fetchTransactions, fetchInvitations]);

    // Initial load
    useEffect(() => {
        if (session) {
            refreshData();
        }
    }, [session, refreshData]);

    const dailyCheckin = async () => {
        if (!session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/${role}/checkin`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                },
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.message || '打卡失败');

            await fetchBalance();
            return data;
        } catch (err: any) {
            throw err;
        }
    };

    const createInvitation = async (inviteeType: 'user' | 'lawyer') => {
        if (!session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/${role}/invite`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ invitee_type: inviteeType }),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || '生成邀请码失败');

            await fetchInvitations();
            return data;
        } catch (err: any) {
            throw err;
        }
    };

    const recharge = async (amount: number) => {
        if (!isLawyer || !session) return;
        try {
            const response = await fetch(`${API_BASE}/api/points/lawyer/recharge`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${session.access_token}`,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ amount }),
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || '充值失败');

            await fetchBalance();
            return data;
        } catch (err: any) {
            throw err;
        }
    };

    return {
        balance,
        transactions,
        invitations,
        loading,
        error,
        refreshData,
        dailyCheckin,
        createInvitation,
        recharge
    };
}

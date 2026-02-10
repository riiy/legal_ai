import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { API_BASE } from '../utils/api';
import { useAuth } from './AuthContext';
import { useLawyerAuth } from './LawyerAuthContext';
import { PointAccount, Transaction, InvitationCode } from '../types/api';

interface PointsContextType {
    balance: number;
    transactions: Transaction[];
    invitations: InvitationCode[];
    loading: boolean;
    error: string | null;
    refreshData: () => void;
    dailyCheckin: () => Promise<any>;
    createInvitation: (inviteeType: 'user' | 'lawyer') => Promise<any>;
    recharge: (amount: number) => Promise<any>;
}

const PointsContext = createContext<PointsContextType | null>(null);

export function PointsProvider({ children }: { children: React.ReactNode }) {
    const { session: userSession } = useAuth();
    const { lawyer, session: lawyerSession } = useLawyerAuth();
    const [balance, setBalance] = useState<number>(0);
    const [transactions, setTransactions] = useState<Transaction[]>([]);
    const [invitations, setInvitations] = useState<InvitationCode[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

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
                const data: PointAccount = await response.json();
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
        if (!session) return;
        setLoading(true);
        Promise.all([fetchBalance(), fetchTransactions(), fetchInvitations()])
            .catch(err => {
                console.error('Failed to refresh points data:', err);
                setError('Failed to refresh data');
            })
            .finally(() => setLoading(false));
    }, [fetchBalance, fetchTransactions, fetchInvitations, session]);

    // Initial load - only runs when session changes
    useEffect(() => {
        if (session) {
            refreshData();
        } else {
            // Reset state when session is gone
            setBalance(0);
            setTransactions([]);
            setInvitations([]);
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

    return (
        <PointsContext.Provider value={{
            balance,
            transactions,
            invitations,
            loading,
            error,
            refreshData,
            dailyCheckin,
            createInvitation,
            recharge
        }}>
            {children}
        </PointsContext.Provider>
    );
}

export function usePointsContext() {
    const context = useContext(PointsContext);
    if (!context) {
        throw new Error('usePointsContext must be used within a PointsProvider');
    }
    return context;
}

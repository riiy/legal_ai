/**
 * Shared case data types used across the application
 */

export interface CaseData {
    id?: string;
    conversation: Array<{ role: 'user' | 'assistant'; content: string }>;
    evidence: Array<{ id: string; name: string; type: string; file?: File }>;
    evidenceChecklist?: Array<{ item: string; status: 'available' | 'missing' }>;
    winRate?: number | null;
    totalPointsCost?: number;
    analysis?: {
        winRate: number;
        summary: string;
        verdict: string;
        detailedVerdict?: string;
        legalField?: string;
        successJustification?: string[];
    };
    createdAt?: string;
    updatedAt?: string;
    status?: 'draft' | 'completed';
}

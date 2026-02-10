
import { renderHook, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { useCases } from '../useCases';
import * as AuthContext from '../../contexts/AuthContext';
import { createWrapper } from '../../test-utils/test-providers';

// Mock AuthContext
vi.mock('../../contexts/AuthContext', () => ({
    useAuth: vi.fn(),
}));

describe('useCases mapping', () => {
    const mockSession = {
        access_token: 'fake-token',
        token_type: 'bearer',
    };

    beforeEach(() => {
        (AuthContext.useAuth as any).mockReturnValue({
            session: mockSession,
        });
        global.fetch = vi.fn();
    });

    afterEach(() => {
        vi.clearAllMocks();
    });

    it('should correctly map camelCase analysis fields', async () => {
        const mockCasesResponse = {
            cases: [
                {
                    id: '123',
                    user_id: 'user1',
                    status: 'draft',
                    conversation: [],
                    evidence: [],
                    evidence_checklist: [],
                    created_at: '2023-01-01T00:00:00Z',
                    updated_at: '2023-01-01T00:00:00Z',
                    win_rate: 60,
                    analysis: {
                        winRate: 60,
                        summary: 'Test Summary',
                        verdict: 'Test Verdict',
                        legalField: 'Labor',
                        successJustification: ['Point 1', 'Point 2']
                    },
                },
            ],
        };

        (global.fetch as any).mockResolvedValue({
            ok: true,
            json: async () => mockCasesResponse,
        });

        const { result } = renderHook(() => useCases(), { wrapper: createWrapper() });

        await waitFor(() => {
            expect(result.current.cases).toHaveLength(1);
        });

        const caseData = result.current.cases[0];

        expect(caseData.analysis).toBeDefined();
        expect(caseData.analysis?.winRate).toBe(60);
        expect(caseData.analysis?.summary).toBe('Test Summary');
        // The hook maps 'verdict' or 'verdictPrediction' to 'verdict'
        expect(caseData.analysis?.verdict).toBe('Test Verdict');
        expect(caseData.analysis?.legalField).toBe('Labor');
        expect(caseData.analysis?.successJustification).toEqual(['Point 1', 'Point 2']);
    });

    it('should correctly map weird mixed case analysis fields', async () => {
        const mockCasesResponse = {
            cases: [
                {
                    id: '456',
                    user_id: 'user1',
                    status: 'draft',
                    conversation: [],
                    evidence: [],
                    evidence_checklist: [],
                    created_at: '2023-01-01T00:00:00Z',
                    updated_at: '2023-01-01T00:00:00Z',
                    win_rate: null,
                    analysis: {
                        win_rate: "80", // valid snake_case string
                        summary: 'Summary 2',
                        verdict_prediction: 'Verdict 2',
                        legal_field: 'Civil',
                        success_justification: ['Justification 1']
                    },
                },
            ],
        };

        (global.fetch as any).mockResolvedValue({
            ok: true,
            json: async () => mockCasesResponse,
        });

        const { result } = renderHook(() => useCases(), { wrapper: createWrapper() });

        await waitFor(() => {
            expect(result.current.cases).toHaveLength(1);
        });

        const caseData = result.current.cases[0];

        expect(caseData.analysis?.winRate).toBe(80);
        expect(caseData.analysis?.verdict).toBe('Verdict 2');
        expect(caseData.analysis?.legalField).toBe('Civil');
    });
});

import { render, screen, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { LawyerRecommendation } from '../LawyerRecommendation';
import { TestProviders } from '../../test-utils/test-providers';
import * as AuthContext from '../../contexts/AuthContext';

// Mock AuthContext
vi.mock('../../contexts/AuthContext', () => ({
    useAuth: vi.fn(),
}));

// Mock matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(), // deprecated
    removeListener: vi.fn(), // deprecated
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

const mockLawyerResponse = [
    {
        id: '1',
        name: 'Test Lawyer',
        lawFirm: 'Test Firm',
        licenseNumber: '123',
        specialties: ['Civil'],
        experience: 5,
        rating: 4.5,
        case_count: 10,
        win_rate: 85,
        location: 'Test City',
        phone: '123456789',
        email: 'test@example.com',
        introduction: 'Intro',
        tags: ['Tag1'],
        verified: true,
        isEmailVerified: true
    }
];

global.fetch = vi.fn();

describe('LawyerRecommendation API Integration', () => {
    const mockSession = {
        access_token: 'fake-token',
        token_type: 'bearer',
    };

    beforeEach(() => {
        vi.clearAllMocks();
        (AuthContext.useAuth as any).mockReturnValue({
            session: mockSession,
        });
        (global.fetch as any).mockResolvedValue({
            ok: true,
            json: async () => mockLawyerResponse,
        });
    });

    it('calls API with legal_field from analysis and case_id', async () => {
        const caseData = {
            conversation: [],
            evidence: [],
            analysis: {
                winRate: 80,
                summary: 'summary',
                verdict: 'verdict',
                legalField: 'Contract Dispute' // Specific field
            },
            id: 'case-123'
        };

        render(
            <TestProviders>
                <LawyerRecommendation caseData={caseData as any} onPrev={vi.fn()} />
            </TestProviders>
        );

        await waitFor(() => {
            expect(global.fetch).toHaveBeenCalledWith(
                expect.stringContaining('/api/lawyer/recommend'),
                expect.objectContaining({
                    method: 'POST',
                    body: expect.stringContaining('"legal_field":"Contract Dispute"')
                })
            );
        });
        
        // Check case_id
        await waitFor(() => {
             expect(global.fetch).toHaveBeenCalledWith(
                expect.stringContaining('/api/lawyer/recommend'),
                expect.objectContaining({
                    body: expect.stringContaining('"case_id":"case-123"')
                })
            );
        });
    });

     it('calls API with fallback legal_field if analysis missing', async () => {
        const caseData = {
            conversation: [{ role: 'user', content: 'My landlord kept my deposit (押金)' }],
            evidence: [],
            // No analysis
            id: 'case-456'
        };

        render(
            <TestProviders>
                <LawyerRecommendation caseData={caseData as any} onPrev={vi.fn()} />
            </TestProviders>
        );

        await waitFor(() => {
            expect(global.fetch).toHaveBeenCalledWith(
                expect.stringContaining('/api/lawyer/recommend'),
                expect.objectContaining({
                    method: 'POST',
                    body: expect.stringContaining('"legal_field":"房屋租赁纠纷"') // Expected fallback for '押金'
                })
            );
        });
    });

    it('renders verified badge and stats correctly', async () => {
        const caseData = {
            conversation: [],
            evidence: [],
            analysis: { winRate: 80, legalField: 'Civil' },
            id: 'case-1'
        };

        render(
            <TestProviders>
                <LawyerRecommendation caseData={caseData as any} onPrev={vi.fn()} />
            </TestProviders>
        );

        await waitFor(() => {
            expect(screen.getByText('Test Lawyer')).toBeTruthy();
        });

        // Check verified badge
        expect(screen.getByText('已认证')).toBeTruthy();

        // Check stats
        expect(screen.getByText('10+')).toBeTruthy(); // 10 cases
        expect(screen.getByText('85%')).toBeTruthy(); // 85 win_rate
        expect(screen.getByText('Test Firm')).toBeTruthy();
    });

    it('does not render recommendation badge based on id 1', async () => {
        const caseData = {
            conversation: [],
            evidence: [],
            analysis: { winRate: 80, legalField: 'Civil' },
            id: 'case-1'
        };

        render(
            <TestProviders>
                <LawyerRecommendation caseData={caseData as any} onPrev={vi.fn()} />
            </TestProviders>
        );
        
        await waitFor(() => {
            expect(screen.getByText('Test Lawyer')).toBeTruthy();
        });

        expect(screen.queryByText('推荐')).toBeNull();
    });
});

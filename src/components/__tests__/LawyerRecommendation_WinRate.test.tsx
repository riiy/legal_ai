import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect } from 'vitest';
import { LawyerRecommendation } from '../../features/user/LawyerRecommendation';
import { TestProviders } from '../../test-utils/test-providers';
import * as AuthContext from '../../contexts/AuthContext';

// Mock AuthContext
vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

describe('LawyerRecommendation Win Rate Display', () => {
  const mockSession = {
    access_token: 'fake-token',
    token_type: 'bearer',
  };

  const mockCaseData = {
    conversation: [{ role: 'user', content: 'Test' }],
    evidence: [],
    analysis: {
      winRate: 92,
      summary: 'Summary',
      verdict: 'Verdict',
    },
  };

  it('displays case win rate at the top', () => {
    // Mock AuthContext
    (AuthContext.useAuth as any).mockReturnValue({
      session: mockSession,
    });

    // Mock fetch for lawyer recommendations
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [],
    });

    render(
      <TestProviders>
        <LawyerRecommendation caseData={mockCaseData as any} onPrev={vi.fn()} />
      </TestProviders>,
    );

    expect(screen.getByText('92%')).toBeDefined();
    expect(screen.getByText(/胜算分析/)).toBeDefined();
  });
});

import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { LawyerRecommendation } from '../LawyerRecommendation';

describe('LawyerRecommendation Win Rate Display', () => {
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
    // Mock fetch for lawyer recommendations
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [],
    });

    render(<LawyerRecommendation caseData={mockCaseData as any} onPrev={vi.fn()} />);
    
    expect(screen.getByText('92%')).toBeDefined();
    expect(screen.getByText(/胜算分析/)).toBeDefined();
  });
});

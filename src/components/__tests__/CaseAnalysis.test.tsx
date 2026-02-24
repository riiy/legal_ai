import { render, screen, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { useState } from 'react';
import { CaseAnalysis } from '../../features/user/CaseAnalysis';
import * as AuthContext from '../../contexts/AuthContext';

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

describe('CaseAnalysis', () => {
  const mockCaseData = {
    id: 'case1',
    conversation: [{ role: 'user', content: 'Test Problem' }],
    evidence: [],
  };

  const mockHandlers = {
    onUpdateAnalysis: vi.fn(),
    onNext: vi.fn(),
    onPrev: vi.fn(),
  };

  beforeEach(() => {
    (AuthContext.useAuth as any).mockReturnValue({
      session: { access_token: 'fake-token' },
    });
    global.fetch = vi.fn();
    vi.clearAllMocks();
  });

  it('shows analyzing state then results', async () => {
    const mockReport = {
      winRate: 85,
      summary: 'Test Summary',
      verdict: 'Test Verdict',
      legalField: 'Test Field',
      successJustification: ['Justification 1'],
      nextSteps: ['Step 1'],
      analysis: 'Test Analysis Content',
      detailedVerdict: undefined,
    };

    const mockReportBackend = {
      win_rate: 85,
      summary: 'Test Summary',
      verdict_prediction: 'Test Verdict',
      legal_field: 'Test Field',
      success_justification: ['Justification 1'],
      next_steps: ['Step 1'],
      analysis: 'Test Analysis Content',
    };

    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockReportBackend,
    });

    const TestWrapper = () => {
      const [caseData, setCaseData] = useState<any>(mockCaseData);
      return (
        <CaseAnalysis
          {...mockHandlers}
          caseData={caseData}
          onUpdateAnalysis={(analysis: any) => {
            mockHandlers.onUpdateAnalysis(analysis);
            setCaseData({ ...caseData, analysis });
          }}
        />
      );
    };

    render(<TestWrapper />);

    expect(screen.getByText(/AI正在分析您的案情/)).toBeDefined();

    await waitFor(
      () => {
        expect(screen.getByText('85%')).toBeDefined();
      },
      { timeout: 3000 },
    );

    expect(screen.getByText('Test Summary')).toBeDefined();
    expect(screen.getByText('Test Analysis Content')).toBeDefined();
    expect(mockHandlers.onUpdateAnalysis).toHaveBeenCalledWith(mockReport);
  });
});

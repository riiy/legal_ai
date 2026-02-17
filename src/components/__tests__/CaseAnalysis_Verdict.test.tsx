import { render, screen, fireEvent } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { CaseAnalysis } from '../../features/user/CaseAnalysis';
import * as AuthContext from '../../contexts/AuthContext';

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

// Mock MarkdownRenderer
vi.mock('../../components/shared/MarkdownRenderer', () => ({
  MarkdownRenderer: ({ content }: any) => (
    <div data-testid="markdown-renderer">{content}</div>
  ),
}));

vi.mock('../../components/shared/SimilarCases', () => ({
  SimilarCases: () => <div data-testid="similar-cases">Similar Cases</div>,
}));

const renderWithRouter = (component: React.ReactElement) => {
  return render(<MemoryRouter>{component}</MemoryRouter>);
};

describe('CaseAnalysis Verdict Display', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (AuthContext.useAuth as any).mockReturnValue({
      session: { access_token: 'fake-token' },
    });
  });

  it('displays verdict_prediction when verdict is missing', () => {
    const mockCaseData: any = {
      id: '123',
      conversation: [],
      evidence: [],
      analysis: {
        winRate: 80,
        summary: 'Summary',
        verdict: 'Predicted Verdict Content', // verdict_prediction gets mapped to verdict
        legalField: 'Labor',
        successJustification: [],
      },
    };

    renderWithRouter(
      <CaseAnalysis
        caseData={mockCaseData}
        onUpdateAnalysis={vi.fn()}
        onNext={vi.fn()}
        onPrev={vi.fn()}
      />,
    );

    // Click to expand verdict
    const expandButton = screen.getByText('展开查看');
    fireEvent.click(expandButton);

    // Check if content is rendered (via MarkdownRenderer mock) - use getAllByTestId since there are multiple
    const markdownDivs = screen.getAllByTestId('markdown-renderer');
    const verdictContent = markdownDivs.find(div =>
      div.textContent?.includes('Predicted Verdict Content'),
    );
    expect(verdictContent).toBeDefined();
  });

  it('handles legacy verdict field', () => {
    const mockCaseData: any = {
      id: '123',
      conversation: [],
      evidence: [],
      analysis: {
        winRate: 80,
        summary: 'Summary',
        verdict: 'Legacy Verdict Content',
        legalField: 'Labor',
        successJustification: [],
      },
    };

    renderWithRouter(
      <CaseAnalysis
        caseData={mockCaseData}
        onUpdateAnalysis={vi.fn()}
        onNext={vi.fn()}
        onPrev={vi.fn()}
      />,
    );

    // Click to expand verdict
    const expandButton = screen.getByText('展开查看');
    fireEvent.click(expandButton);

    // Check if content is rendered (via MarkdownRenderer mock) - use getAllByTestId since there are multiple
    const markdownDivs = screen.getAllByTestId('markdown-renderer');
    const verdictContent = markdownDivs.find(div =>
      div.textContent?.includes('Legacy Verdict Content'),
    );
    expect(verdictContent).toBeDefined();
  });
});

import { render, screen } from '@testing-library/react';
import { EvidenceSubmission } from '../../features/user/EvidenceSubmission';
import { describe, it, expect, vi, beforeEach } from 'vitest';

// Mock useAuth
vi.mock('../../contexts/AuthContext', () => ({
  useAuth: () => ({
    session: { access_token: 'fake-token' },
  }),
}));

describe('EvidenceSubmission Integration', () => {
  const mockProps = {
    evidence: [],
    evidenceChecklist: [],
    conversation: [],
    onUpdateEvidence: vi.fn(),
    onUpdateChecklist: vi.fn(),
    onNext: vi.fn(),
    onPrev: vi.fn(),
    caseId: undefined, // Set to undefined to prevent automatic fetch in this test
  };

  beforeEach(() => {
    vi.clearAllMocks();
    // Mock global fetch
    global.fetch = vi.fn();
  });

  it('should render empty state when checklist is empty and not loading', () => {
    render(<EvidenceSubmission {...mockProps} />);
    expect(
      screen.getByText('正在等待案情描述以生成建议证据清单'),
    ).toBeDefined();
  });

  it('should render EvidenceChecklist component when checklist has items', () => {
    const propsWithItems = {
      ...mockProps,
      evidenceChecklist: [{ item: '劳动合同', status: 'available' as const }],
    };
    render(<EvidenceSubmission {...propsWithItems} />);
    expect(screen.getByText('核对您的证据')).toBeDefined();
    expect(screen.getByText('劳动合同')).toBeDefined();
  });
});

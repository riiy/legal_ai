import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { LawyerDashboard } from '../../features/lawyer/LawyerDashboard';
import * as LawyerAuthContext from '../../contexts/LawyerAuthContext';
import * as LawyerCasesHook from '../../hooks/useLawyerCases';

vi.mock('../../contexts/LawyerAuthContext', () => ({
  useLawyerAuth: vi.fn(),
}));

vi.mock('../../hooks/useLawyerCases', () => ({
  useLawyerCases: vi.fn(),
}));

const renderWithRouter = (component: React.ReactElement) => {
  return render(<MemoryRouter>{component}</MemoryRouter>);
};

vi.mock('../../components/shared/PointsDisplay', () => ({
  PointsDisplay: () => <div>Points</div>,
}));

describe('LawyerDashboard Win Rate Display', () => {
  const mockLawyer = {
    id: 'lawyer1',
    name: 'Test Lawyer',
    email: 'lawyer@example.com',
    lawFirm: 'Test Firm',
    licenseNumber: '123456',
    specialties: ['民事诉讼'],
    phone: '13800000000',
    verified: true,
  };

  beforeEach(() => {
    (LawyerAuthContext.useLawyerAuth as any).mockReturnValue({
      lawyer: mockLawyer,
      logout: vi.fn(),
      updateProfile: vi.fn(),
    });
  });

  it('displays win rate when it is a positive number', () => {
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [
        {
          id: 'case1',
          summary: 'Case with 85% win rate',
          win_rate: 85,
          total_points_cost: 100,
          created_at: '2023-01-01',
          detail_unlocked: false,
        },
      ],
      leads: [],
      isLoading: false,
      unlockDetail: vi.fn(),
      getCaseDetail: vi.fn(),
      unlockLead: vi.fn(),
    });

    renderWithRouter(<LawyerDashboard />);
    expect(screen.getByText('胜率预测 85%')).toBeDefined();
  });

  it('displays win rate when it is 0', () => {
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [
        {
          id: 'case2',
          summary: 'Case with 0% win rate',
          win_rate: 0,
          total_points_cost: 100,
          created_at: '2023-01-01',
          detail_unlocked: false,
        },
      ],
      leads: [],
      isLoading: false,
      unlockDetail: vi.fn(),
      getCaseDetail: vi.fn(),
      unlockLead: vi.fn(),
    });

    renderWithRouter(<LawyerDashboard />);
    expect(screen.getByText('胜率预测 0%')).toBeDefined();
  });

  it('displays fallback when win rate is null', () => {
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [
        {
          id: 'case3',
          summary: 'Case with null win rate',
          win_rate: null,
          total_points_cost: 100,
          created_at: '2023-01-01',
          detail_unlocked: false,
        },
      ],
      leads: [],
      isLoading: false,
      unlockDetail: vi.fn(),
      getCaseDetail: vi.fn(),
      unlockLead: vi.fn(),
    });

    renderWithRouter(<LawyerDashboard />);
    expect(screen.getByText('胜率计算中')).toBeDefined();
  });

  it('displays win rate in detail view', async () => {
    // Mock getCaseDetail
    const mockGetCaseDetail = vi.fn().mockResolvedValue({
      id: 'case1',
      status: 'analyzed',
      win_rate: 88,
      conversation: [],
      evidence: [],
      analysis: {
        summary: 'Detailed summary',
        winRate: 88,
        verdict: 'Verdict',
      },
      total_points_cost: 100,
      created_at: '2023-01-01',
      updated_at: '2023-01-01',
      user_contact: null,
    });

    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [
        {
          id: 'case1',
          summary: 'Case 1',
          win_rate: 88,
          total_points_cost: 100,
          created_at: '2023-01-01',
          detail_unlocked: true,
        },
      ],
      leads: [],
      isLoading: false,
      unlockDetail: vi.fn(),
      getCaseDetail: mockGetCaseDetail,
      unlockLead: vi.fn(),
    });

    // We need to import fireEvent and waitFor
    const { fireEvent, waitFor } = await import('@testing-library/react');

    renderWithRouter(<LawyerDashboard />);

    // Find the "查看详情" button and click it
    const viewButton = screen.getByText('查看详情');
    fireEvent.click(viewButton);

    // Wait for detail view to load and check for win rate
    // Note: The specific text depends on how we implement the detail view.
    // Assuming we use a similar label.
    await waitFor(() => {
      // We expect the detail view to be visible.
      // Let's check for a specific header or element in the detail view.
      expect(screen.getByText('案件详情')).toBeDefined();
      expect(screen.getByText('胜率预测 88%')).toBeDefined();
    });
  });
});

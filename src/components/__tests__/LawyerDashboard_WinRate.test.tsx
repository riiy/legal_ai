import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { LawyerDashboard } from '../LawyerDashboard';
import * as LawyerAuthContext from '../../contexts/LawyerAuthContext';
import * as LawyerCasesHook from '../../hooks/useLawyerCases';

vi.mock('../../contexts/LawyerAuthContext', () => ({
  useLawyerAuth: vi.fn(),
}));

vi.mock('../../hooks/useLawyerCases', () => ({
  useLawyerCases: vi.fn(),
}));

vi.mock('../PointsDisplay', () => ({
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
      cases: [{
        id: 'case1',
        summary: 'Case with 85% win rate',
        win_rate: 85,
        total_points_cost: 100,
        created_at: '2023-01-01',
        detail_unlocked: false,
      }],
      isLoading: false,
      unlockDetail: vi.fn(),
    });

    render(<LawyerDashboard />);
    expect(screen.getByText('胜率预测 85%')).toBeDefined();
  });

  it('displays win rate when it is 0', () => {
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [{
        id: 'case2',
        summary: 'Case with 0% win rate',
        win_rate: 0,
        total_points_cost: 100,
        created_at: '2023-01-01',
        detail_unlocked: false,
      }],
      isLoading: false,
      unlockDetail: vi.fn(),
    });

    render(<LawyerDashboard />);
    expect(screen.getByText('胜率预测 0%')).toBeDefined();
  });

  it('does not display win rate when it is null', () => {
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: [{
        id: 'case3',
        summary: 'Case with null win rate',
        win_rate: null,
        total_points_cost: 100,
        created_at: '2023-01-01',
        detail_unlocked: false,
      }],
      isLoading: false,
      unlockDetail: vi.fn(),
    });

    render(<LawyerDashboard />);
    const winRateElement = screen.queryByText(/胜率预测/);
    expect(winRateElement).toBeNull();
  });
});
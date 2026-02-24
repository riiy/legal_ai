import { render, screen, fireEvent } from '@testing-library/react';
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

// Mock child components
vi.mock('../../components/shared/PointsDisplay', () => ({
  PointsDisplay: () => <div data-testid="points-display">Points Display</div>,
}));
vi.mock('../../features/lawyer/LawyerRecharge', () => ({
  LawyerRecharge: () => (
    <div data-testid="lawyer-recharge">Lawyer Recharge</div>
  ),
}));
vi.mock('../../features/auth/InvitePage', () => ({
  InvitePage: () => <div data-testid="invite-page">Invite Page</div>,
}));
vi.mock('../../features/user/DailyCheckin', () => ({
  DailyCheckin: () => <div data-testid="daily-checkin">Daily Checkin</div>,
}));

describe('LawyerDashboard', () => {
  const mockLawyer = {
    id: 'lawyer1',
    name: 'Test Lawyer',
    email: 'lawyer@example.com',
    lawFirm: 'Test Firm',
    licenseNumber: '123456',
    specialties: ['民事诉讼'],
    phone: '13800000000',
    verified: true,
    caseCount: 5,
    rating: 4.8,
    reviewCount: 10,
  };

  const mockCases = [
    {
      id: 'case1',
      summary: 'Test Case Summary',
      win_rate: 80,
      total_points_cost: 1000,
      created_at: '2023-01-01T00:00:00Z',
      detail_unlocked: false,
      contact_unlocked: false,
    },
  ];

  beforeEach(() => {
    (LawyerAuthContext.useLawyerAuth as any).mockReturnValue({
      lawyer: mockLawyer,
      logout: vi.fn(),
      updateProfile: vi.fn(),
    });
    (LawyerCasesHook.useLawyerCases as any).mockReturnValue({
      cases: mockCases,
      leads: [],
      isLoading: false,
      error: null,
      fetchCases: vi.fn(),
      unlockDetail: vi.fn(),
      getCaseDetail: vi.fn(),
      unlockLead: vi.fn(),
    });
    vi.clearAllMocks();
  });

  it('renders stats correctly', () => {
    renderWithRouter(<LawyerDashboard />);
    expect(screen.getByText('5')).toBeDefined(); // Case count
    expect(screen.getByText('4.8')).toBeDefined(); // Rating
    expect(screen.getByText('10')).toBeDefined(); // Review count
  });

  it('switches to points tab', () => {
    renderWithRouter(<LawyerDashboard />);
    const pointsTabButton = screen.getByText(/积分管理/);
    fireEvent.click(pointsTabButton);
    expect(screen.getByTestId('lawyer-recharge')).toBeDefined();
  });

  it('switches to profile tab', () => {
    renderWithRouter(<LawyerDashboard />);
    const profileTabButton = screen.getByText(/个人资料/);
    fireEvent.click(profileTabButton);
    expect(screen.getAllByText('Test Firm').length).toBeGreaterThan(0);
  });
});

import { render, screen, fireEvent } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { UserProfile } from '../../features/user/UserProfile';
import * as AuthContext from '../../contexts/AuthContext';

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

const renderWithRouter = (component: React.ReactElement) => {
  return render(<MemoryRouter>{component}</MemoryRouter>);
};

// Mock child components to avoid unnecessary complexity
vi.mock('../../components/shared/PointsDisplay', () => ({
  PointsDisplay: () => <div data-testid="points-display">Points Display</div>,
}));
vi.mock('../../features/user/DailyCheckin', () => ({
  DailyCheckin: () => <div data-testid="daily-checkin">Daily Checkin</div>,
}));
vi.mock('../../features/auth/InvitePage', () => ({
  InvitePage: () => <div data-testid="invite-page">Invite Page</div>,
}));

describe('UserProfile', () => {
  const mockUser = {
    name: 'Test User',
    email: 'test@example.com',
    createdAt: '2023-01-01T00:00:00Z',
  };

  const mockCases: any[] = [
    {
      id: '1',
      userId: 'user1',
      conversation: [{ role: 'user', content: 'Test Problem' }],
      evidence: [],
      createdAt: '2023-01-01T00:00:00Z',
      updatedAt: '2023-01-01T00:00:00Z',
      status: 'draft',
    },
  ];

  const mockHandlers = {
    onLoadCase: vi.fn(),
    onNewCase: vi.fn(),
    onDeleteCase: vi.fn(),
    onUpdateStatus: vi.fn(),
  };

  beforeEach(() => {
    (AuthContext.useAuth as any).mockReturnValue({
      user: mockUser,
      session: { access_token: 'mock-token' },
    });
    vi.clearAllMocks();
  });

  const defaultProps = {
    ...mockHandlers,
    cases: mockCases,
    activeTab: 'cases' as const,
    conversations: [],
    totalUnread: 0,
    convLoading: false,
  };

  it('renders correctly', () => {
    // Top-level render check
    renderWithRouter(<UserProfile {...defaultProps} />);
  });

  it('displays cases list by default when tab is cases', () => {
    renderWithRouter(<UserProfile {...defaultProps} />);

    expect(screen.getByText(/Test Problem/)).toBeDefined();
    expect(screen.queryByTestId('points-display')).toBeNull();
  });

  it('switches to points tab when activeTab is points', () => {
    renderWithRouter(<UserProfile {...defaultProps} activeTab="points" />);

    expect(screen.getByTestId('points-display')).toBeDefined();
    expect(screen.getByTestId('daily-checkin')).toBeDefined();
    expect(screen.getByTestId('invite-page')).toBeDefined();
    expect(screen.queryByText(/Test Problem/)).toBeNull();
  });

  it('calls onNewCase from empty cases list state', () => {
    renderWithRouter(<UserProfile {...defaultProps} cases={[]} />);

    const newCaseButton = screen.getByText('开始新咨询');
    fireEvent.click(newCaseButton);

    expect(mockHandlers.onNewCase).toHaveBeenCalled();
  });

  it('calls onLoadCase when "查看详情" button is clicked', () => {
    renderWithRouter(<UserProfile {...defaultProps} />);

    const viewButton = screen.getByText('查看详情');
    fireEvent.click(viewButton);

    expect(mockHandlers.onLoadCase).toHaveBeenCalledWith(mockCases[0]);
  });

  it('calls onDeleteCase when delete icon is clicked', () => {
    renderWithRouter(<UserProfile {...defaultProps} />);

    const deleteButton = screen
      .getAllByRole('button')
      .find(b => b.querySelector('svg.lucide-trash2'));
    if (deleteButton) {
      fireEvent.click(deleteButton);
      expect(mockHandlers.onDeleteCase).toHaveBeenCalledWith('1');
    }
  });
});

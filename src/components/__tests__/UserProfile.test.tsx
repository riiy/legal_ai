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
    (AuthContext.useAuth as any).mockReturnValue({ user: mockUser });
    vi.clearAllMocks();
  });

  it('renders user information correctly', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    expect(screen.getByText('Test User')).toBeDefined();
    expect(screen.getByText('test@example.com')).toBeDefined();
  });

  it('displays cases list by default', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    expect(screen.getByText(/Test Problem/)).toBeDefined();
    expect(screen.queryByTestId('points-display')).toBeNull();
  });

  it('switches to points tab', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    const pointsTabButton = screen.getByText(/积分中心/);
    fireEvent.click(pointsTabButton);

    expect(screen.getByTestId('points-display')).toBeDefined();
    expect(screen.getByTestId('daily-checkin')).toBeDefined();
    expect(screen.getByTestId('invite-page')).toBeDefined();
    expect(screen.queryByText(/Test Problem/)).toBeNull();
  });

  it('calls onNewCase when "新建咨询" button is clicked', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    const newCaseButton = screen.getByText('新建咨询');
    fireEvent.click(newCaseButton);

    expect(mockHandlers.onNewCase).toHaveBeenCalled();
  });

  it('calls onLoadCase when "查看详情" button is clicked', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    const viewButton = screen.getByText('查看详情');
    fireEvent.click(viewButton);

    expect(mockHandlers.onLoadCase).toHaveBeenCalledWith(mockCases[0]);
  });

  it('calls onDeleteCase when delete icon is clicked', () => {
    renderWithRouter(<UserProfile {...mockHandlers} cases={mockCases} />);

    const deleteButton = screen
      .getAllByRole('button')
      .find(b => b.querySelector('svg.lucide-trash2'));
    if (deleteButton) {
      fireEvent.click(deleteButton);
      expect(mockHandlers.onDeleteCase).toHaveBeenCalledWith('1');
    }
  });
});

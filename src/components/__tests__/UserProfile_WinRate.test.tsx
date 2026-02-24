import { render, screen } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { UserProfile } from '../../features/user/UserProfile';
import * as AuthContext from '../../contexts/AuthContext';

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

vi.mock('../PointsDisplay', () => ({
  PointsDisplay: () => <div>Points</div>,
}));

vi.mock('../DailyCheckin', () => ({
  DailyCheckin: () => <div>Checkin</div>,
}));

vi.mock('../InvitePage', () => ({
  InvitePage: () => <div>Invite</div>,
}));

vi.mock('../../contexts/PointsContext', () => ({
  usePointsContext: () => ({
    points: 100,
    history: [],
    loading: false,
    error: null,
    fetchPoints: vi.fn(),
    fetchHistory: vi.fn(),
    checkinStatus: { hasCheckedInToday: false, recentCheckins: [] },
    invitations: [],
    stats: { totalInvites: 0, pointsEarned: 0 },
    generateInviteLink: vi.fn(),
  }),
  PointsProvider: ({ children }: any) => <>{children}</>,
}));

describe('UserProfile Win Rate Display', () => {
  const mockUser = {
    name: 'Test User',
    email: 'user@example.com',
    createdAt: '2023-01-01',
  };

  beforeEach(() => {
    (AuthContext.useAuth as any).mockReturnValue({
      user: mockUser,
    });
  });

  const baseCase = {
    id: 'case1',
    userId: 'user1',
    conversation: [{ role: 'user', content: 'Test case' }],
    evidence: [],
    createdAt: '2023-01-01',
    updatedAt: '2023-01-01',
    status: 'draft',
  };

  it('displays win rate from analysis when positive', () => {
    const cases = [
      {
        ...baseCase,
        analysis: {
          winRate: 85,
          summary: 'summary',
          verdict: 'verdict',
        },
      },
    ];

    render(
      <UserProfile
        cases={cases as any}
        activeTab="cases"
        conversations={[]}
        totalUnread={0}
        convLoading={false}
        onLoadCase={vi.fn()}
        onNewCase={vi.fn()}
        onDeleteCase={vi.fn()}
        onUpdateStatus={vi.fn()}
      />,
    );
    expect(screen.getByText('胜算 85%')).toBeDefined();
  });

  it('displays win rate from analysis when 0', () => {
    const cases = [
      {
        ...baseCase,
        analysis: {
          winRate: 0,
          summary: 'summary',
          verdict: 'verdict',
        },
      },
    ];

    render(
      <UserProfile
        cases={cases as any}
        activeTab="cases"
        conversations={[]}
        totalUnread={0}
        convLoading={false}
        onLoadCase={vi.fn()}
        onNewCase={vi.fn()}
        onDeleteCase={vi.fn()}
        onUpdateStatus={vi.fn()}
      />,
    );
    expect(screen.getByText('胜算 0%')).toBeDefined();
  });

  // This test expects to fail currently because UserProfile likely doesn't check top-level win_rate
  it('displays win rate from top-level property when analysis is missing', () => {
    const cases = [
      {
        ...baseCase,
        winRate: 75, // Note: camelCase because that's what the component likely expects from useCases hook
        analysis: undefined,
      },
    ];

    render(
      <UserProfile
        cases={cases as any}
        activeTab="cases"
        conversations={[]}
        totalUnread={0}
        convLoading={false}
        onLoadCase={vi.fn()}
        onNewCase={vi.fn()}
        onDeleteCase={vi.fn()}
        onUpdateStatus={vi.fn()}
      />,
    );
    expect(screen.getByText('胜算 75%')).toBeDefined();
  });
});

import { renderHook, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { usePoints } from '../usePoints';
import { PointsProvider } from '../../contexts/PointsContext';
import * as AuthContext from '../../contexts/AuthContext';
import * as LawyerAuthContext from '../../contexts/LawyerAuthContext';

// Mock AuthContext
vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
  AuthContext: { Provider: ({ children }: any) => children },
}));

// Mock LawyerAuthContext
vi.mock('../../contexts/LawyerAuthContext', () => ({
  useLawyerAuth: vi.fn(),
  LawyerAuthContext: { Provider: ({ children }: any) => children },
}));

describe('usePoints', () => {
  const mockUserSession = {
    access_token: 'user-token',
    token_type: 'bearer',
  };

  beforeEach(() => {
    (AuthContext.useAuth as any).mockReturnValue({
      session: mockUserSession,
    });
    (LawyerAuthContext.useLawyerAuth as any).mockReturnValue({
      lawyer: null,
      session: null,
    });
    global.fetch = vi.fn();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should fetch user balance successfully', async () => {
    const mockBalanceResponse = {
      balance: 100,
      total_earned: 150,
      total_spent: 50,
    };


    (global.fetch as any).mockImplementation((url: string) => {
      if (url.includes('/balance')) {
        return Promise.resolve({
          ok: true,
          json: async () => mockBalanceResponse,
        });
      }
      if (url.includes('/transactions')) {
        return Promise.resolve({
          ok: true,
          json: async () => ({ transactions: [] }),
        });
      }
      if (url.includes('/invitations')) {
        return Promise.resolve({
          ok: true,
          json: async () => ({ codes: [] }),
        });
      }
      return Promise.resolve({ ok: true, json: async () => ({}) });
    });

    const wrapper = ({ children }: { children: React.ReactNode }) => (
      <PointsProvider>{children}</PointsProvider>
    );

    const { result } = renderHook(() => usePoints(), { wrapper });

    await waitFor(() => {
      expect(result.current.balance).toBe(100);
    });

    // Check if fetch was called with correct URL
    expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/points/user/balance'), expect.any(Object));
  });
});

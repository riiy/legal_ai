import { renderHook, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { usePoints } from '../usePoints';
import * as AuthContext from '../../contexts/AuthContext';
import * as LawyerAuthContext from '../../contexts/LawyerAuthContext';

vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

vi.mock('../../contexts/LawyerAuthContext', () => ({
  useLawyerAuth: vi.fn(),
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
        return Promise.resolve({ ok: true, json: async () => ({}) });
    });

    const { result } = renderHook(() => usePoints());

    await waitFor(() => {
        expect(result.current.balance).toBe(100);
    });

    expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/points/user/balance'), expect.any(Object));
  });
});

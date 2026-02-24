import { renderHook, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { useCases } from '../useCases';
import * as AuthContext from '../../contexts/AuthContext';
import { CasesProvider } from '../../contexts/CasesContext';

// Mock AuthContext
vi.mock('../../contexts/AuthContext', () => ({
  useAuth: vi.fn(),
}));

describe('useCases', () => {
  const mockSession = {
    access_token: 'fake-token',
    token_type: 'bearer',
  };

  beforeEach(() => {
    (AuthContext.useAuth as any).mockReturnValue({
      session: mockSession,
    });
    global.fetch = vi.fn();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should fetch cases successfully', async () => {
    const mockCasesResponse = {
      cases: [
        {
          id: '1',
          user_id: 'user1',
          status: 'draft',
          conversation: [],
          evidence: [],
          evidence_checklist: [],
          created_at: '2023-01-01T00:00:00Z',
          updated_at: '2023-01-01T00:00:00Z',
          analysis: null,
          win_rate: null,
        },
      ],
    };

    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockCasesResponse,
    });

    const { result } = renderHook(() => useCases(), {
      wrapper: CasesProvider,
    });

    await waitFor(() => {
      expect(result.current.cases).toHaveLength(1);
    });

    expect(result.current.cases[0].id).toBe('1');
    expect(result.current.isLoading).toBe(false);
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/cases'),
      expect.any(Object),
    );
  });

  it('should handle fetch error', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: false,
      status: 500,
      json: async () => ({}),
    });

    const { result } = renderHook(() => useCases(), {
      wrapper: CasesProvider,
    });

    await waitFor(() => {
      expect(result.current.error).toBeTruthy();
    });

    expect(result.current.cases).toHaveLength(0);
  });
  it('should not fetch cases again if session token is unchanged', async () => {
    const mockCasesResponse = { cases: [] };
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockCasesResponse,
    });

    (AuthContext.useAuth as any).mockReturnValue({
      session: { access_token: 'token-stable', token_type: 'bearer' },
    });

    // First render
    const { rerender } = renderHook(() => useCases(), {
      wrapper: CasesProvider,
    });

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledTimes(1);
    });

    // Re-render with same session implicitly
    rerender();

    // Also simulate component re-render by calling hook again?
    // rerender() does that.

    // Force a re-render with explicitly same session object (simulating parent re-render)
    (AuthContext.useAuth as any).mockReturnValue({
      session: { access_token: 'token-stable', token_type: 'bearer' },
    });
    rerender();

    // Should still be 1 call because token is same
    expect(global.fetch).toHaveBeenCalledTimes(1);

    // Now change token
    (AuthContext.useAuth as any).mockReturnValue({
      session: { access_token: 'token-new', token_type: 'bearer' },
    });
    // Rerender the hook. Note: Context updates might not propagate via rerender() here without context value change,
    // but here we are changing AuthContext return value which CasesProvider listens to.
    // However, CasesProvider is inside the wrapper.
    // We need to re-render the wrapper too or rely on AuthContext change being picked up if AuthContext was part of the tree.
    // But AuthContext is mocked. CasesProvider calls useAuth().
    // Since useAuth is mocked module-level, CasesProvider will see the new return value on its next render.
    // We need to trigger CasesProvider re-render.

    // Actually, `rerender` with `wrapper` option re-renders the wrapper too?
    // Let's assume it does or use a different testing strategy if it fails.
    rerender();

    // Should trigger another fetch
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledTimes(2);
    });
  });
});

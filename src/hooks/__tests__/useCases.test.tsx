import { renderHook, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { useCases } from '../useCases';
import * as AuthContext from '../../contexts/AuthContext';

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

    const { result } = renderHook(() => useCases());

    await waitFor(() => {
        expect(result.current.cases).toHaveLength(1);
    });

    expect(result.current.cases[0].id).toBe('1');
    expect(result.current.isLoading).toBe(false);
    expect(global.fetch).toHaveBeenCalledWith(expect.stringContaining('/api/cases'), expect.any(Object));
  });

  it('should handle fetch error', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: false,
      status: 500,
    });

    const { result } = renderHook(() => useCases());

    await waitFor(() => {
        expect(result.current.error).toBeTruthy();
    });
    
    expect(result.current.cases).toHaveLength(0);
  });
});

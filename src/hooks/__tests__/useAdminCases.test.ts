import { renderHook, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useAdminCases } from '../useAdminCases';
import * as authContext from '../../contexts/AdminAuthContext';

global.fetch = vi.fn();

describe('useAdminCases', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.spyOn(authContext, 'useAdminAuth').mockReturnValue({
      session: { access_token: 'fake-token' },
      admin: { email: 'admin@test.com' },
      login: vi.fn(),
      logout: vi.fn(),
      refreshSession: vi.fn(),
    } as any);
  });

  it('should initialize with default states', () => {
    const { result } = renderHook(() => useAdminCases());

    expect(result.current.cases).toEqual([]);
    expect(result.current.total).toBe(0);
    expect(result.current.currentPage).toBe(1);
    expect(result.current.isLoading).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it('should fetch cases successfully', async () => {
    const mockResponse = {
      cases: [
        {
          id: 'case-1',
          user_id: 'user-1',
          user_email: 'user@test.com',
          user_name: 'User 1',
          status: 'analyzed',
          win_rate: 0.8,
          total_points_cost: 100,
          created_at: '2024-01-01',
          updated_at: '2024-01-02',
        },
      ],
      total: 1,
      page: 1,
      page_size: 20,
    };

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminCases());

    act(() => {
      result.current.fetchCases();
    });

    expect(result.current.isLoading).toBe(true);

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.cases).toHaveLength(1);
    expect(result.current.cases[0].userId).toBe('user-1');
    expect(result.current.cases[0].winRate).toBe(0.8);
    expect(result.current.total).toBe(1);
    expect(result.current.error).toBeNull();
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/cases?page=1&page_size=20'),
      expect.objectContaining({
        headers: { Authorization: 'Bearer fake-token' },
      }),
    );
  });

  it('should handle search with params', async () => {
    const mockResponse = { cases: [], total: 0, page: 2, page_size: 10 };
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminCases());

    act(() => {
      result.current.fetchCases({
        page: 2,
        pageSize: 10,
        search: 'test',
        status: 'completed',
      });
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining(
        'page=2&page_size=10&status=completed&search=test',
      ),
      expect.any(Object),
    );
    expect(result.current.currentPage).toBe(2);
  });

  it('should handle fetch errors', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: false,
    });

    const { result } = renderHook(() => useAdminCases());

    act(() => {
      result.current.fetchCases();
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBe('Failed to fetch cases');
    expect(result.current.cases).toEqual([]);
  });

  it('should update case status successfully', async () => {
    // First populate cases
    const mockResponse = {
      cases: [{ id: 'case-1', status: 'draft' }],
      total: 1,
      page: 1,
      page_size: 20,
    };
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminCases());
    act(() => {
      result.current.fetchCases();
    });
    await waitFor(() => expect(result.current.isLoading).toBe(false));

    // Now update status
    (global.fetch as any).mockResolvedValueOnce({ ok: true });

    let success = false;
    act(() => {
      result.current
        .updateCaseStatus('case-1', 'completed')
        .then(s => (success = s));
    });

    await waitFor(() => {
      expect(success).toBe(true);
      expect(result.current.cases[0].status).toBe('completed');
    });

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/cases/case-1/status'),
      expect.objectContaining({
        method: 'PUT',
        body: JSON.stringify({ status: 'completed' }),
      }),
    );
  });

  it('should handle update case status errors', async () => {
    (global.fetch as any).mockResolvedValueOnce({ ok: false });

    const { result } = renderHook(() => useAdminCases());

    let success = true;
    act(() => {
      result.current
        .updateCaseStatus('case-1', 'completed')
        .then(s => (success = s));
    });

    await waitFor(() => {
      expect(success).toBe(false);
      expect(result.current.error).toBe('Failed to update case status');
    });
  });

  it('should do nothing if no session token', async () => {
    vi.spyOn(authContext, 'useAdminAuth').mockReturnValue({
      session: null,
    } as any);

    const { result } = renderHook(() => useAdminCases());

    act(() => {
      result.current.fetchCases();
    });

    let updateSuccess = true;
    act(() => {
      result.current
        .updateCaseStatus('1', 'completed')
        .then(s => (updateSuccess = s));
    });

    await waitFor(() => {
      expect(updateSuccess).toBe(false);
    });

    expect(global.fetch).not.toHaveBeenCalled();
  });
});

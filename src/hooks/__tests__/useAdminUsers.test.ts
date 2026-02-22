import { renderHook, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useAdminUsers } from '../useAdminUsers';
import * as authContext from '../../contexts/AdminAuthContext';

global.fetch = vi.fn();

describe('useAdminUsers', () => {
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
    const { result } = renderHook(() => useAdminUsers());

    expect(result.current.users).toEqual([]);
    expect(result.current.total).toBe(0);
    expect(result.current.currentPage).toBe(1);
    expect(result.current.isLoading).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it('should fetch users successfully', async () => {
    const mockResponse = {
      users: [
        {
          id: '1',
          email: 'test@example.com',
          name: 'Test User',
          is_email_verified: true,
          created_at: '2024-01-01',
          case_count: 5,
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

    const { result } = renderHook(() => useAdminUsers());

    act(() => {
      result.current.fetchUsers();
    });

    expect(result.current.isLoading).toBe(true);

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.users).toHaveLength(1);
    expect(result.current.users[0].caseCount).toBe(5);
    expect(result.current.total).toBe(1);
    expect(result.current.error).toBeNull();
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/users?page=1&page_size=20'),
      expect.objectContaining({
        headers: { Authorization: 'Bearer fake-token' },
      }),
    );
  });

  it('should handle search with params', async () => {
    const mockResponse = { users: [], total: 0, page: 2, page_size: 10 };
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminUsers());

    act(() => {
      result.current.fetchUsers({ page: 2, pageSize: 10, search: 'test' });
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('page=2&page_size=10&search=test'),
      expect.any(Object),
    );
    expect(result.current.currentPage).toBe(2);
  });

  it('should handle fetch errors', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: false,
    });

    const { result } = renderHook(() => useAdminUsers());

    act(() => {
      result.current.fetchUsers();
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBe('Failed to fetch users');
    expect(result.current.users).toEqual([]);
  });

  it('should do nothing if no session token', async () => {
    vi.spyOn(authContext, 'useAdminAuth').mockReturnValue({
      session: null,
    } as any);

    const { result } = renderHook(() => useAdminUsers());

    act(() => {
      result.current.fetchUsers();
    });

    expect(global.fetch).not.toHaveBeenCalled();
    expect(result.current.isLoading).toBe(false);
  });
});

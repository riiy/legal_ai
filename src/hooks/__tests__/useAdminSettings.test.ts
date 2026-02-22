import { renderHook, act, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useAdminSettings } from '../useAdminSettings';
import * as authContext from '../../contexts/AdminAuthContext';

global.fetch = vi.fn();

describe('useAdminSettings', () => {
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
    const { result } = renderHook(() => useAdminSettings());

    expect(result.current.settings).toEqual([]);
    expect(result.current.logs).toEqual([]);
    expect(result.current.isLoading).toBe(false);
    expect(result.current.error).toBeNull();
  });

  it('should fetch settings successfully', async () => {
    const mockResponse = [
      {
        key: 'TEST_SETTING',
        value: '123',
        type: 'string',
        description: 'test',
        is_active: true,
      },
    ];

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminSettings());

    act(() => {
      result.current.fetchSettings();
    });

    expect(result.current.isLoading).toBe(true);

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.settings).toHaveLength(1);
    expect(result.current.settings[0].key).toBe('TEST_SETTING');
    expect(result.current.error).toBeNull();
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/settings'),
      expect.objectContaining({
        headers: { Authorization: 'Bearer fake-token' },
      }),
    );
  });

  it('should update settings successfully', async () => {
    const mockUpdates = [{ key: 'TEST_SETTING', value: 'new_value' }];
    const mockResponse = [
      {
        key: 'TEST_SETTING',
        value: 'new_value',
        type: 'string',
        description: 'test',
        is_active: true,
      },
    ];

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminSettings());

    let resultData: any = null;
    act(() => {
      result.current
        .updateSettings(mockUpdates)
        .then(data => (resultData = data));
    });

    expect(result.current.isLoading).toBe(true);

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
      expect(resultData).toEqual(mockResponse);
      expect(result.current.settings[0].value).toBe('new_value');
    });

    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/settings'),
      expect.objectContaining({
        method: 'PUT',
        body: JSON.stringify({ settings: mockUpdates }),
      }),
    );
  });

  it('should fetch logs successfully', async () => {
    const mockResponse = [
      { id: 'log-1', key: 'TEST_SETTING', old_value: 'old', new_value: 'new' },
    ];

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useAdminSettings());

    act(() => {
      result.current.fetchLogs(50, 10);
    });

    expect(result.current.isLoading).toBe(true);

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.logs).toHaveLength(1);
    expect(result.current.logs[0].id).toBe('log-1');
    expect(result.current.error).toBeNull();
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/admin/settings/logs?limit=50&offset=10'),
      expect.any(Object),
    );
  });

  it('should handle fetch errors', async () => {
    (global.fetch as any).mockResolvedValueOnce({
      ok: false,
    });

    const { result } = renderHook(() => useAdminSettings());

    act(() => {
      result.current.fetchSettings();
    });

    await waitFor(() => {
      expect(result.current.isLoading).toBe(false);
    });

    expect(result.current.error).toBe('Failed to fetch settings');
    expect(result.current.settings).toEqual([]);
  });

  it('should do nothing if no session', async () => {
    vi.spyOn(authContext, 'useAdminAuth').mockReturnValue({
      session: null,
    } as any);

    const { result } = renderHook(() => useAdminSettings());

    act(() => {
      result.current.fetchSettings();
    });

    let updateResult: any = null;
    act(() => {
      result.current
        .updateSettings([{ key: 'test', value: 'test' }])
        .then(res => (updateResult = res));
    });

    await waitFor(() => {
      expect(updateResult).toBeUndefined();
    });

    expect(global.fetch).not.toHaveBeenCalled();
  });
});

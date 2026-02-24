import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AdminSettings } from '../../features/admin/AdminSettings';
import { useAdminSettings } from '../../hooks/useAdminSettings';

vi.mock('../../hooks/useAdminSettings', () => ({
  useAdminSettings: vi.fn(),
}));

describe('AdminSettings', () => {
  const mockFetchSettings = vi.fn();
  const mockUpdateSettings = vi.fn();
  const mockFetchLogs = vi.fn();

  const mockSettings = [
    {
      key: 'user_register_points',
      value: 100,
      description: 'Registration bonus',
      type: 'int',
    },
    {
      key: 'system_active',
      value: true,
      description: 'Is system active',
      type: 'bool',
    },
  ];

  const mockLogs = [
    {
      id: 'log-1',
      key: 'user_register_points',
      old_value: '50',
      new_value: '100',
      admin_id: 'admin-1',
      created_at: '2023-01-01T00:00:00Z',
    },
  ];

  beforeEach(() => {
    vi.clearAllMocks();
    (useAdminSettings as any).mockReturnValue({
      settings: mockSettings,
      logs: mockLogs,
      isLoading: false,
      error: null,
      fetchSettings: mockFetchSettings,
      updateSettings: mockUpdateSettings,
      fetchLogs: mockFetchLogs,
    });
  });

  it('renders settings fields correctly', () => {
    render(<AdminSettings />);

    expect(screen.getByText('系统设置')).toBeDefined();

    // settings keys
    expect(screen.getByText('user_register_points')).toBeDefined();
    expect(screen.getByText('system_active')).toBeDefined();

    // check input initial values
    const inputs = screen.getAllByRole('spinbutton'); // for type="number"
    expect(inputs.length).toBeGreaterThan(0);
    expect((inputs[0] as HTMLInputElement).value).toBe('100');
  });

  it('updates input value', () => {
    render(<AdminSettings />);

    const input = screen.getAllByRole('spinbutton')[0];
    fireEvent.change(input, { target: { value: '200' } });

    expect((input as HTMLInputElement).value).toBe('200');
  });

  it('saves settings with correct type casting', async () => {
    mockUpdateSettings.mockResolvedValue(true);
    render(<AdminSettings />);

    // Change value
    const input = screen.getAllByRole('spinbutton')[0];
    fireEvent.change(input, { target: { value: '200' } });

    const saveButton = screen.getByRole('button', { name: /保存更改/i });
    fireEvent.click(saveButton);

    await waitFor(() => {
      // It sends back the whole array with updated values and correct cast
      expect(mockUpdateSettings).toHaveBeenCalledWith([
        { key: 'user_register_points', value: 200 },
        { key: 'system_active', value: true },
      ]);
    });

    expect(screen.getByText('设置已成功保存')).toBeDefined();
  });

  it('shows error message if present', () => {
    (useAdminSettings as any).mockReturnValue({
      settings: mockSettings,
      logs: mockLogs,
      isLoading: false,
      error: 'Failed to load',
      fetchSettings: mockFetchSettings,
      updateSettings: mockUpdateSettings,
      fetchLogs: mockFetchLogs,
    });

    render(<AdminSettings />);
    expect(screen.getByText('Failed to load')).toBeDefined();
  });

  it('toggles logs view and fetches logs', () => {
    render(<AdminSettings />);

    const toggleLogsBtn = screen.getByRole('button', { name: /查看日志/i });
    fireEvent.click(toggleLogsBtn);

    expect(mockFetchLogs).toHaveBeenCalledTimes(1);

    // Logs table should be visible
    expect(screen.getByText('操作人')).toBeDefined();
    expect(screen.getByText('50')).toBeDefined(); // old value
    expect(screen.getByText('100')).toBeDefined(); // new value

    // Button text changes
    const hideLogsBtn = screen.getByRole('button', { name: /隐藏日志/i });
    expect(hideLogsBtn).toBeDefined();
  });
});

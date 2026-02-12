import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { AdminDashboard } from '../../features/admin/AdminDashboard';
import * as AdminAuthContext from '../../contexts/AdminAuthContext';
import * as useAdminStatsHook from '../../hooks/useAdminStats';

vi.mock('../../contexts/AdminAuthContext', () => ({
  useAdminAuth: vi.fn(),
}));

vi.mock('../../hooks/useAdminStats', () => ({
  useAdminStats: vi.fn(),
}));

describe('AdminDashboard', () => {
  const mockAdmin = {
    name: 'Admin User',
    email: 'admin@example.com',
  };

  const mockLawyersResponse = {
    lawyers: [
      {
        id: 'lawyer1',
        name: 'Lawyer One',
        email: 'lawyer1@example.com',
        law_firm: 'Firm One',
        license_number: 'LN123',
        specialties: ['Specialty 1'],
        phone: '1234567890',
        verified: false,
        created_at: '2023-01-01T00:00:00Z',
      },
    ],
    total: 1,
    page: 1,
    page_size: 10,
  };

  const mockStats = {
    users: {
      total: 100,
      new_week: 10,
      new_month: 25,
    },
    lawyers: {
      total: 50,
      verified: 30,
      unverified: 20,
      new_week: 5,
      new_month: 12,
    },
    cases: {
      total: 200,
      draft: 50,
      analyzed: 100,
      completed: 50,
      new_week: 20,
      new_month: 45,
    },
    points: {
      total_issued: 10000,
      total_spent: 3000,
      circulating: 7000,
    },
  };

  beforeEach(() => {
    (AdminAuthContext.useAdminAuth as any).mockReturnValue({
      admin: mockAdmin,
      session: { access_token: 'admin-token' },
      logout: vi.fn(),
    });
    (useAdminStatsHook.useAdminStats as any).mockReturnValue({
      stats: mockStats,
      isLoading: false,
      error: null,
      fetchStats: vi.fn(),
    });
    global.fetch = vi.fn();
    vi.clearAllMocks();
  });

  it('renders lawyer list correctly', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockLawyersResponse,
    });

    render(<AdminDashboard />);

    // Switch to lawyers tab
    const lawyersTab = screen.getByText('律师管理');
    fireEvent.click(lawyersTab);

    await waitFor(() => {
      expect(screen.getAllByText('Lawyer One').length).toBeGreaterThan(0);
    });

    expect(screen.getAllByText('Firm One').length).toBeGreaterThan(0);
    expect(screen.getAllByText('待认证').length).toBeGreaterThan(0);
  });

  it('calls verify endpoint when clicking "通过认证"', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockLawyersResponse,
    });

    render(<AdminDashboard />);

    // Switch to lawyers tab
    const lawyersTab = screen.getByText('律师管理');
    fireEvent.click(lawyersTab);

    await waitFor(() => {
      expect(screen.getAllByText('通过认证').length).toBeGreaterThan(0);
    });

    const verifyButtons = screen.getAllByText('通过认证');
    const verifyButton = verifyButtons[0]; // Click the first one

    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => ({ success: true }),
    });

    fireEvent.click(verifyButton);

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/admin/lawyers/lawyer1/verify'),
        expect.any(Object),
      );
    });
  });
});

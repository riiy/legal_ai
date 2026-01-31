import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { AdminDashboard } from '../AdminDashboard';
import * as AdminAuthContext from '../../contexts/AdminAuthContext';

vi.mock('../../contexts/AdminAuthContext', () => ({
  useAdminAuth: vi.fn(),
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

  beforeEach(() => {
    (AdminAuthContext.useAdminAuth as any).mockReturnValue({
      admin: mockAdmin,
      session: { access_token: 'admin-token' },
      logout: vi.fn(),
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
    
    await waitFor(() => {
        expect(screen.getByText('Lawyer One')).toBeDefined();
    });

    expect(screen.getByText('Firm One')).toBeDefined();
    expect(screen.getAllByText('待认证').length).toBeGreaterThan(0);
  });

  it('calls verify endpoint when clicking "通过认证"', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockLawyersResponse,
    });

    render(<AdminDashboard />);
    
    await waitFor(() => {
        expect(screen.getByText('通过认证')).toBeDefined();
    });

    const verifyButton = screen.getByText('通过认证');
    
    (global.fetch as any).mockResolvedValue({
        ok: true,
        json: async () => ({ success: true })
    });

    fireEvent.click(verifyButton);

    await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith(
            expect.stringContaining('/api/admin/lawyers/lawyer1/verify'),
            expect.any(Object)
        );
    });
  });
});

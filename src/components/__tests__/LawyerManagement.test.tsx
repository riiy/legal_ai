import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AdminLawyerManagement } from '../../features/admin/AdminLawyerManagement';
import { useAdminLawyers } from '../../hooks/useAdminLawyers';
import { useAdminStats } from '../../hooks/useAdminStats';

// Mock hooks
vi.mock('../../hooks/useAdminLawyers', () => ({
  useAdminLawyers: vi.fn(),
}));

vi.mock('../../hooks/useAdminStats', () => ({
  useAdminStats: vi.fn(),
}));

describe('AdminLawyerManagement', () => {
  const mockFetchLawyers = vi.fn();
  const mockVerifyLawyer = vi.fn();
  const mockFetchStats = vi.fn();

  const mockLawyers = [
    {
      id: 'lawyer-1',
      name: 'Jane Smith',
      email: 'jane@example.com',
      lawFirm: 'Justice Firm',
      licenseNumber: 'L123456789',
      specialties: ['Criminal Law'],
      phone: '12345678901',
      verified: false,
      createdAt: '2023-01-01T00:00:00Z',
    },
    {
      id: 'lawyer-2',
      name: 'Tom Jones',
      email: 'tom@example.com',
      lawFirm: 'Legal Experts',
      licenseNumber: 'L987654321',
      specialties: ['Civil Law'],
      phone: '10987654321',
      verified: true,
      createdAt: '2023-01-02T00:00:00Z',
    },
  ];

  const mockStats = {
    lawyers: {
      total: 2,
      verified: 1,
      unverified: 1,
    },
  };

  beforeEach(() => {
    vi.clearAllMocks();
    (useAdminLawyers as any).mockReturnValue({
      lawyers: mockLawyers,
      total: 2,
      isLoading: false,
      actionLoading: false,
      fetchLawyers: mockFetchLawyers,
      verifyLawyer: mockVerifyLawyer,
    });
    (useAdminStats as any).mockReturnValue({
      data: mockStats,
      refetch: mockFetchStats,
    });
  });

  it('renders stats correctly', () => {
    render(<AdminLawyerManagement />);
    expect(screen.getByText('总律师数')).toBeDefined();
    expect(screen.getAllByText('2').length).toBeGreaterThan(0);

    expect(screen.getAllByText('已认证').length).toBeGreaterThan(0);
    expect(screen.getAllByText('1').length).toBeGreaterThan(0);

    expect(screen.getAllByText('待认证').length).toBeGreaterThan(0);
  });

  it('fetches lawyers on mount', () => {
    render(<AdminLawyerManagement />);
    expect(mockFetchLawyers).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      search: '',
      verified: null,
    });
    expect(mockFetchStats).toHaveBeenCalled();
  });

  it('filters by verification status', () => {
    render(<AdminLawyerManagement />);

    // The filter area has a button for "已认证"
    const verifiedButtons = screen.getAllByRole('button', { name: '已认证' });
    const verifiedFilterBtn = verifiedButtons[0];

    fireEvent.click(verifiedFilterBtn);
    expect(mockFetchLawyers).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      search: '',
      verified: true,
    });
  });

  it('filters by search input', () => {
    render(<AdminLawyerManagement />);

    const searchInput = screen.getByPlaceholderText('搜索姓名、邮箱或律所...');
    fireEvent.change(searchInput, { target: { value: 'Jane' } });

    expect(mockFetchLawyers).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      search: 'Jane',
      verified: null,
    });
  });

  it('verifies a lawyer from the table view', async () => {
    mockVerifyLawyer.mockResolvedValue(true);
    render(<AdminLawyerManagement />);

    // "通过认证" button is present for unverified lawyers
    const verifyButtons = screen.getAllByRole('button', { name: '通过认证' });
    fireEvent.click(verifyButtons[0]);

    await waitFor(() => {
      expect(mockVerifyLawyer).toHaveBeenCalledWith('lawyer-1', true);
    });
  });

  it('unverifies a lawyer from the table view', async () => {
    mockVerifyLawyer.mockResolvedValue(true);
    render(<AdminLawyerManagement />);

    const unverifyButtons = screen.getAllByRole('button', { name: '撤销认证' });
    fireEvent.click(unverifyButtons[0]);

    await waitFor(() => {
      expect(mockVerifyLawyer).toHaveBeenCalledWith('lawyer-2', false);
    });
  });

  it('opens modal, checks details, and can close', async () => {
    render(<AdminLawyerManagement />);

    const viewButtons = screen.getAllByTitle('查看详情');
    fireEvent.click(viewButtons[0]); // open modal for lawyer-1

    // Modal title
    expect(await screen.findByText('律师详情')).toBeDefined();

    // Should show specialties
    expect(screen.getByText('Criminal Law')).toBeDefined();

    // Close it
    const closeBtn = screen.getAllByRole('button', { name: '关闭' })[0];
    fireEvent.click(closeBtn);

    await waitFor(() => {
      expect(screen.queryByText('律师详情')).toBeNull();
    });
  });
});

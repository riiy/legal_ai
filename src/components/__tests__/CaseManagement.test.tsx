import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AdminCaseManagement } from '../../features/admin/AdminCaseManagement';
import { useAdminCases } from '../../hooks/useAdminCases';
import { useAdminStats } from '../../hooks/useAdminStats';

// Mock hooks
vi.mock('../../hooks/useAdminCases', () => ({
  useAdminCases: vi.fn(),
}));

vi.mock('../../hooks/useAdminStats', () => ({
  useAdminStats: vi.fn(),
}));

describe('AdminCaseManagement', () => {
  const mockFetchCases = vi.fn();
  const mockUpdateCaseStatus = vi.fn();
  const mockFetchStats = vi.fn();

  const mockCases = [
    {
      id: 'case-1',
      status: 'draft',
      winRate: 50,
      totalPointsCost: 100,
      createdAt: '2023-01-01T00:00:00Z',
      updatedAt: '2023-01-02T00:00:00Z',
      userName: 'John Doe',
      userEmail: 'john@example.com',
    },
  ];

  const mockStats = {
    cases: {
      total: 10,
      draft: 2,
      analyzed: 3,
      completed: 5,
    },
  };

  beforeEach(() => {
    vi.clearAllMocks();
    (useAdminCases as any).mockReturnValue({
      cases: mockCases,
      total: 1,
      isLoading: false,
      fetchCases: mockFetchCases,
      updateCaseStatus: mockUpdateCaseStatus,
    });
    (useAdminStats as any).mockReturnValue({
      data: mockStats,
      refetch: mockFetchStats,
    });
  });

  it('renders the header and stats correctly', () => {
    render(<AdminCaseManagement />);
    expect(screen.getByText('案件管理')).toBeDefined();

    expect(screen.getByText('总案件')).toBeDefined();
    expect(screen.getByText('10')).toBeDefined();

    expect(screen.getAllByText('已完成').length).toBeGreaterThan(0);
    expect(screen.getByText('5')).toBeDefined();
  });

  it('fetches cases on mount', () => {
    render(<AdminCaseManagement />);
    expect(mockFetchCases).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      status: undefined,
      search: '',
    });
    expect(mockFetchStats).toHaveBeenCalled();
  });

  it('filters cases by status when clicking filter buttons', () => {
    render(<AdminCaseManagement />);
    const draftButton = screen.getByRole('button', { name: '草稿' });
    fireEvent.click(draftButton);
    expect(mockFetchCases).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      status: 'draft',
      search: '',
    });
  });

  it('filters cases by search term', () => {
    render(<AdminCaseManagement />);
    const searchInput = screen.getByPlaceholderText('搜索用户邮箱...');
    fireEvent.change(searchInput, { target: { value: 'john' } });
    expect(mockFetchCases).toHaveBeenCalledWith({
      page: 1,
      pageSize: 10,
      status: undefined,
      search: 'john',
    });
  });

  it('opens and closes the case detail modal', async () => {
    render(<AdminCaseManagement />);

    // Find view button inside the list
    const viewButton = screen.getByTitle('查看详情');
    fireEvent.click(viewButton);

    // Modal should be open
    expect(await screen.findByText('案件详情')).toBeDefined();

    // Details in modal, use getAllByText because table also shows email
    expect(screen.getAllByText('john@example.com').length).toBeGreaterThan(0);

    // Close modal
    const closeButton = screen.getByRole('button', { name: '关闭' });
    fireEvent.click(closeButton);

    await waitFor(() => {
      expect(screen.queryByText('案件详情')).toBeNull();
    });
  });

  it('updates case status inside the modal', async () => {
    mockUpdateCaseStatus.mockResolvedValue(true);
    render(<AdminCaseManagement />);

    const viewButton = screen.getByTitle('查看详情');
    fireEvent.click(viewButton);

    // wait for modal
    const modalTitle = await screen.findByText('案件详情');
    expect(modalTitle).toBeDefined();

    // There are two "已完成" buttons, the second one is in the modal.
    const completeButtons = screen.getAllByRole('button', { name: '已完成' });
    const modalCompleteBtn = completeButtons[completeButtons.length - 1]; // last one is the modal action

    fireEvent.click(modalCompleteBtn);

    await waitFor(() => {
      expect(mockUpdateCaseStatus).toHaveBeenCalledWith('case-1', 'completed');
    });
  });
});

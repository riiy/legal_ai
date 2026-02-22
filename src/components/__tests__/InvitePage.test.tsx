import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { InvitePage } from '../../features/auth/InvitePage';
import { usePoints } from '../../hooks/usePoints';

vi.mock('../../hooks/usePoints', () => ({
  usePoints: vi.fn(),
}));

describe('InvitePage', () => {
  const mockCreateInvitation = vi.fn();
  const mockRefreshData = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();

    // Mock clipboard
    Object.assign(navigator, {
      clipboard: {
        writeText: vi.fn(),
      },
    });
  });

  it('renders correctly when no invitations exist', () => {
    (usePoints as any).mockReturnValue({
      invitations: [],
      createInvitation: mockCreateInvitation,
      loading: false,
      refreshData: mockRefreshData,
    });

    render(<InvitePage />);

    expect(mockRefreshData).toHaveBeenCalledTimes(1);
    expect(screen.getByText('邀请好友')).toBeDefined();
    expect(
      screen.getByRole('button', { name: /获取\/生成邀请码/i }),
    ).toBeDefined();
  });

  it('creates an invitation when button is clicked', async () => {
    (usePoints as any).mockReturnValue({
      invitations: [],
      createInvitation: mockCreateInvitation,
      loading: false,
      refreshData: mockRefreshData,
    });

    render(<InvitePage />);

    const createBtn = screen.getByRole('button', { name: /获取\/生成邀请码/i });
    fireEvent.click(createBtn);

    expect(mockCreateInvitation).toHaveBeenCalledWith('user');
  });

  it('renders correctly when an invitation exists', () => {
    const mockInvites = [
      { code: 'INVITE123', type: 'user', created_at: '2023-01-01T00:00:00Z' },
    ];
    (usePoints as any).mockReturnValue({
      invitations: mockInvites,
      createInvitation: mockCreateInvitation,
      loading: false,
      refreshData: mockRefreshData,
    });

    render(<InvitePage />);

    expect(screen.getByText('INVITE123')).toBeDefined();
    expect(screen.getByText('永久有效 • 可重复使用')).toBeDefined();

    // The link input field
    const input = screen.getByRole('textbox');
    expect((input as HTMLInputElement).value).toContain('INVITE123');
  });

  it('copies code to clipboard', () => {
    const mockInvites = [
      { code: 'INVITE123', type: 'user', created_at: '2023-01-01T00:00:00Z' },
    ];
    (usePoints as any).mockReturnValue({
      invitations: mockInvites,
      createInvitation: mockCreateInvitation,
      loading: false,
      refreshData: mockRefreshData,
    });

    render(<InvitePage />);

    const copyCodeBtn = screen.getByRole('button', { name: /复制邀请码/i });
    fireEvent.click(copyCodeBtn);

    expect(navigator.clipboard.writeText).toHaveBeenCalledWith('INVITE123');
  });

  it('copies link to clipboard', () => {
    const mockInvites = [
      { code: 'INVITE123', type: 'user', created_at: '2023-01-01T00:00:00Z' },
    ];
    (usePoints as any).mockReturnValue({
      invitations: mockInvites,
      createInvitation: mockCreateInvitation,
      loading: false,
      refreshData: mockRefreshData,
    });

    render(<InvitePage />);

    const copyLinkBtn = screen.getByRole('button', { name: /复制链接/i });
    fireEvent.click(copyLinkBtn);

    const expectedLink = `${window.location.protocol}//${window.location.host}/?invitation_code=INVITE123`;
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(expectedLink);

    // Button text should temporarily change
    expect(screen.getByRole('button', { name: '已复制' })).toBeDefined();
  });
});

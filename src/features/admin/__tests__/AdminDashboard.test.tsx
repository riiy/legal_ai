import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { AdminDashboard } from '../AdminDashboard';
import * as adminAuthContext from '../../../contexts/AdminAuthContext';

// Mock sub-components to isolate testing to the Dashboard itself
vi.mock('../AdminOverview', () => ({
  AdminOverview: () => (
    <div data-testid="admin-overview">AdminOverview Mock</div>
  ),
}));
vi.mock('../AdminUserManagement', () => ({
  AdminUserManagement: () => (
    <div data-testid="admin-user-management">AdminUserManagement Mock</div>
  ),
}));
vi.mock('../AdminCaseManagement', () => ({
  AdminCaseManagement: () => (
    <div data-testid="admin-case-management">AdminCaseManagement Mock</div>
  ),
}));
vi.mock('../AdminFeedbackManagement', () => ({
  AdminFeedbackManagement: () => (
    <div data-testid="admin-feedback-management">
      AdminFeedbackManagement Mock
    </div>
  ),
}));
vi.mock('../AdminLawyerManagement', () => ({
  AdminLawyerManagement: () => (
    <div data-testid="admin-lawyer-management">AdminLawyerManagement Mock</div>
  ),
}));
vi.mock('../AdminSettings', () => ({
  AdminSettings: () => (
    <div data-testid="admin-settings">AdminSettings Mock</div>
  ),
}));

// Mock sheet component to prevent hydration issues
vi.mock('../../../components/ui/sheet', () => ({
  Sheet: ({ children }: any) => <div data-testid="sheet">{children}</div>,
  SheetTrigger: ({ children }: any) => (
    <div data-testid="sheet-trigger">{children}</div>
  ),
  SheetContent: ({ children }: any) => (
    <div data-testid="sheet-content">{children}</div>
  ),
  SheetHeader: ({ children }: any) => (
    <div data-testid="sheet-header">{children}</div>
  ),
  SheetTitle: ({ children }: any) => (
    <div data-testid="sheet-title">{children}</div>
  ),
  SheetDescription: ({ children }: any) => (
    <div data-testid="sheet-description">{children}</div>
  ),
}));

describe('AdminDashboard', () => {
  const mockLogout = vi.fn();

  beforeEach(() => {
    vi.resetAllMocks();
    vi.spyOn(adminAuthContext, 'useAdminAuth').mockReturnValue({
      admin: { id: '1', email: 'admin@test.com', name: 'Test Admin' },
      session: { access_token: 'valid-token' },
      login: vi.fn(),
      logout: mockLogout,
      refreshSession: vi.fn(),
      isLoading: false,
    } as any);
  });

  it('should render the dashboard header and default overview tab', () => {
    render(<AdminDashboard />);

    expect(screen.queryByText('Test Admin')).not.toBeNull();
    expect(screen.queryByText('admin@test.com')).not.toBeNull();

    // Defaults to overview
    expect(screen.queryByTestId('admin-overview')).not.toBeNull();
  });

  it('should switch to users tab when user management button is clicked', () => {
    render(<AdminDashboard />);

    const usersButtons = screen.getAllByText('用户管理');
    // Click the one in the desktop sidebar
    fireEvent.click(usersButtons[1]); // The first one might be in the mobile menu (rendered twice by SidebarContent)

    expect(screen.queryByTestId('admin-user-management')).not.toBeNull();
    expect(screen.queryByTestId('admin-overview')).toBeNull();
  });

  it('should switch to lawyers tab', () => {
    render(<AdminDashboard />);

    const lawyersButtons = screen.getAllByText('律师管理');
    fireEvent.click(lawyersButtons[1]);

    expect(screen.queryByTestId('admin-lawyer-management')).not.toBeNull();
  });

  it('should switch to cases tab', () => {
    render(<AdminDashboard />);

    const casesButtons = screen.getAllByText('案件管理');
    fireEvent.click(casesButtons[1]);

    expect(screen.queryByTestId('admin-case-management')).not.toBeNull();
  });

  it('should switch to feedback tab', () => {
    render(<AdminDashboard />);

    const feedbackButtons = screen.getAllByText('反馈管理');
    fireEvent.click(feedbackButtons[1]);

    expect(screen.queryByTestId('admin-feedback-management')).not.toBeNull();
  });

  it('should switch to settings tab', () => {
    render(<AdminDashboard />);

    const settingsButtons = screen.getAllByText('系统设置');
    fireEvent.click(settingsButtons[1]);

    expect(screen.queryByTestId('admin-settings')).not.toBeNull();
  });

  it('should call logout when logout button is clicked', () => {
    render(<AdminDashboard />);

    const logoutBtn = screen.getByTitle('退出登录');
    fireEvent.click(logoutBtn);

    expect(mockLogout).toHaveBeenCalledTimes(1);
  });
});

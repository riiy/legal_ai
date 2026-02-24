import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { LawyerClassicCases } from '../../features/lawyer/LawyerClassicCases';
import { useLawyerAuth } from '../../contexts/LawyerAuthContext';

vi.mock('../../contexts/LawyerAuthContext', () => ({
  useLawyerAuth: vi.fn(),
}));

vi.mock('sonner', () => ({
  toast: {
    success: vi.fn(),
    error: vi.fn(),
  },
}));

describe('LawyerClassicCases', () => {
  const mockSession = { access_token: 'test-token' };
  const mockLawyer = {
    id: 'lawyer-1',
    specialties: ['Civil Law', 'Criminal Law'],
  };

  const mockCases = [
    {
      id: 'case-1',
      lawyerId: 'lawyer-1',
      title: 'Test Case 1',
      summary: 'Summary 1',
      caseType: 'Civil Law',
      clientDemand: 'Demand 1',
      finalResult: 'Result 1',
      created_at: '2023-01-01T00:00:00Z',
      updated_at: '2023-01-01T00:00:00Z',
    },
  ];

  beforeEach(() => {
    vi.clearAllMocks();
    (useLawyerAuth as any).mockReturnValue({
      lawyer: mockLawyer,
      session: mockSession,
    });
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockCases,
    });
    global.confirm = vi.fn().mockReturnValue(true);
  });

  it('renders cases correctly', async () => {
    render(<LawyerClassicCases />);

    // Initial loading state
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining('/api/lawyer/classic-cases'),
      expect.objectContaining({
        headers: {
          Authorization: 'Bearer test-token',
          'Content-Type': 'application/json',
        },
      }),
    );

    expect(await screen.findByText('Test Case 1')).toBeDefined();
    expect(screen.getByText('Summary 1')).toBeDefined();
  });

  it('opens create modal', async () => {
    render(<LawyerClassicCases />);

    // Wait for load
    await screen.findByText('Test Case 1');

    const createBtn = screen.getByRole('button', { name: /添加案例/i });
    fireEvent.click(createBtn);

    expect(screen.getByText('添加经典案例')).toBeDefined();
  });

  it('submits a new case successfully', async () => {
    render(<LawyerClassicCases />);

    // Wait for load
    await screen.findByText('Test Case 1');

    const createBtn = screen.getByRole('button', { name: /添加案例/i });
    fireEvent.click(createBtn);

    // Fill form
    fireEvent.change(screen.getByPlaceholderText('例如：离婚财产分割纠纷案'), {
      target: { value: 'New Case' },
    });
    const typeSelect = screen.getAllByRole('combobox')[0];
    fireEvent.change(typeSelect, { target: { value: 'Civil Law' } });
    fireEvent.change(
      screen.getByPlaceholderText('简要描述案例背景和处理过程...'),
      {
        target: { value: 'New Summary' },
      },
    );
    fireEvent.change(screen.getByPlaceholderText('客户希望达成的目标...'), {
      target: { value: 'New Demand' },
    });
    fireEvent.change(screen.getByPlaceholderText('案件的处理结果...'), {
      target: { value: 'New Result' },
    });

    // Mock the post request
    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: 'new-case' }),
    });

    const saveBtn = screen.getByRole('button', { name: '保存' });
    fireEvent.click(saveBtn);

    await waitFor(() => {
      // It should call fetch again to refresh list
      expect(global.fetch).toHaveBeenCalledTimes(3);
    });
  });

  it('opens edit modal', async () => {
    render(<LawyerClassicCases />);
    await screen.findByText('Test Case 1');

    const editBtn = screen.getByTitle('编辑');
    fireEvent.click(editBtn);

    expect(screen.getByText('编辑经典案例')).toBeDefined();
    expect(
      screen.getByDisplayValue('Test Case 1') as HTMLInputElement,
    ).toBeDefined();
  });

  it('deletes a case', async () => {
    render(<LawyerClassicCases />);
    await screen.findByText('Test Case 1');

    (global.fetch as any).mockResolvedValueOnce({
      ok: true,
      json: async () => ({}),
    });

    const deleteBtn = screen.getByTitle('删除');
    fireEvent.click(deleteBtn);

    expect(global.confirm).toHaveBeenCalled();

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/lawyer/classic-cases/case-1'),
        expect.objectContaining({ method: 'DELETE' }),
      );
    });
  });
});

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { DailyCheckin } from '../../features/user/DailyCheckin';
import { usePoints } from '../../hooks/usePoints';

vi.mock('../../hooks/usePoints', () => ({
  usePoints: vi.fn(),
}));

describe('DailyCheckin', () => {
  const mockDailyCheckin = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
    (usePoints as any).mockReturnValue({
      dailyCheckin: mockDailyCheckin,
    });
  });

  it('renders initial state correctly', () => {
    render(<DailyCheckin />);

    expect(screen.getByText('每日打卡')).toBeDefined();
    expect(screen.getByText('每天打卡可获得 10 积分')).toBeDefined();
    expect(screen.getByRole('button', { name: /立即打卡/i })).toBeDefined();
  });

  it('handles successful checkin', async () => {
    mockDailyCheckin.mockResolvedValue({
      success: true,
      message: '打卡成功，获得 10 积分',
      today_checked: true,
    });

    render(<DailyCheckin />);
    const button = screen.getByRole('button', { name: /立即打卡/i });

    fireEvent.click(button);
    expect(mockDailyCheckin).toHaveBeenCalledTimes(1);

    // Shows success message
    expect(await screen.findByText('打卡成功，获得 10 积分')).toBeDefined();

    // Button changes to checked state
    expect(screen.getByRole('button', { name: /今日已打卡/i })).toBeDefined();
  });

  it('handles already checked in state', async () => {
    mockDailyCheckin.mockResolvedValue({
      success: false,
      message: '今天已经打卡过了',
      today_checked: true,
    });

    render(<DailyCheckin />);
    fireEvent.click(screen.getByRole('button', { name: /立即打卡/i }));

    expect(await screen.findByText('今天已经打卡过了')).toBeDefined();
    expect(screen.getByRole('button', { name: /今日已打卡/i })).toBeDefined();
  });

  it('handles error during checkin', async () => {
    mockDailyCheckin.mockRejectedValue(new Error('Network Error'));

    render(<DailyCheckin />);
    fireEvent.click(screen.getByRole('button', { name: /立即打卡/i }));

    expect(await screen.findByText('Network Error')).toBeDefined();

    // Button should revert back to original state
    expect(screen.getByRole('button', { name: /立即打卡/i })).toBeDefined();
  });
});

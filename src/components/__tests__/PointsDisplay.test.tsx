import { render, screen, fireEvent } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { PointsDisplay } from '../shared/PointsDisplay';
import { usePoints } from '../../hooks/usePoints';

vi.mock('../../hooks/usePoints', () => ({
  usePoints: vi.fn(),
}));

describe('PointsDisplay', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders balance correctly', () => {
    (usePoints as any).mockReturnValue({
      balance: 100,
      loading: false,
      refreshData: vi.fn(),
    });

    render(<PointsDisplay />);
    expect(screen.getByText('100')).toBeDefined();
  });

  it('shows loading state', () => {
    (usePoints as any).mockReturnValue({
      balance: 100,
      loading: true,
      refreshData: vi.fn(),
    });

    render(<PointsDisplay />);
    const refreshButton = screen.getByRole('button');
    const svg = refreshButton.querySelector('svg');
    expect(svg?.classList.contains('animate-spin')).toBe(true);
  });

  it('calls refreshData when button is clicked', () => {
    const refreshDataMock = vi.fn();
    (usePoints as any).mockReturnValue({
      balance: 100,
      loading: false,
      refreshData: refreshDataMock,
    });

    render(<PointsDisplay />);
    const refreshButton = screen.getByRole('button');
    fireEvent.click(refreshButton);
    expect(refreshDataMock).toHaveBeenCalled();
  });
});

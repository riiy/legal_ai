import { render, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { LandingPage } from '../../features/landing/LandingPage';

const renderWithRouter = (component: React.ReactElement) => {
  return render(<MemoryRouter>{component}</MemoryRouter>);
};

describe('LandingPage', () => {
  it('renders the landing page with the main headline', () => {
    const onGetStarted = vi.fn();
    renderWithRouter(<LandingPage onGetStarted={onGetStarted} />);
    expect(screen.getByTestId('landing-page')).toBeDefined();
    expect(screen.getAllByText(/智能法律服务/i).length).toBeGreaterThan(0);
  });

  it('contains links to features and how it works', () => {
    const onGetStarted = vi.fn();
    renderWithRouter(<LandingPage onGetStarted={onGetStarted} />);
    expect(screen.getAllByText(/核心功能/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/如何运作/i).length).toBeGreaterThan(0);
  });
});

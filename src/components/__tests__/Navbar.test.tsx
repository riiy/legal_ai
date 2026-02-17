import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { Navbar } from '../shared/Navbar';

describe('Navbar', () => {
  const defaultProps = {
    onGetStarted: vi.fn(),
  };

  const renderWithRouter = (component: React.ReactElement) => {
    return render(<MemoryRouter>{component}</MemoryRouter>);
  };

  it('renders logo and navigation links', () => {
    renderWithRouter(<Navbar {...defaultProps} />);
    expect(screen.getByText(/AI Legal/i)).toBeDefined();
    expect(screen.getByText(/如何运作/i)).toBeDefined();
    expect(screen.getByText(/核心功能/i)).toBeDefined();
    expect(screen.getByText(/律师入驻/i)).toBeDefined();
  });

  it('calls onGetStarted when login button is clicked', () => {
    renderWithRouter(<Navbar {...defaultProps} />);
    const loginButton = screen.getByRole('button', { name: /登录/i });
    fireEvent.click(loginButton);
    expect(defaultProps.onGetStarted).toHaveBeenCalled();
  });

  it('calls onGetStarted when Get Started button is clicked', () => {
    renderWithRouter(<Navbar {...defaultProps} />);
    const getStartedButton = screen.getByRole('button', { name: /立即开始/i });
    fireEvent.click(getStartedButton);
    expect(defaultProps.onGetStarted).toHaveBeenCalled();
  });
});

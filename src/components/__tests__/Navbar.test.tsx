import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { Navbar } from '../Navbar';

describe('Navbar', () => {
  const defaultProps = {
    onGetStarted: vi.fn(),
  };

  it('renders logo and navigation links', () => {
    render(<Navbar {...defaultProps} />);
    expect(screen.getByText(/AI Legal/i)).toBeDefined();
    expect(screen.getByText(/How it Works/i)).toBeDefined();
    expect(screen.getByText(/Features/i)).toBeDefined();
    expect(screen.getByText(/Lawyer Portal/i)).toBeDefined();
  });

  it('calls onGetStarted when login button is clicked', () => {
    render(<Navbar {...defaultProps} />);
    const loginButton = screen.getByRole('button', { name: /Login/i });
    fireEvent.click(loginButton);
    expect(defaultProps.onGetStarted).toHaveBeenCalled();
  });

  it('calls onGetStarted when Get Started button is clicked', () => {
    render(<Navbar {...defaultProps} />);
    const getStartedButton = screen.getByRole('button', { name: /Get Started/i });
    fireEvent.click(getStartedButton);
    expect(defaultProps.onGetStarted).toHaveBeenCalled();
  });
});

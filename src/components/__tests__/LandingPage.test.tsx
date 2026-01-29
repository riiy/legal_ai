import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { LandingPage } from '../LandingPage';

describe('LandingPage', () => {
  it('renders the landing page with the main headline', () => {
    render(<LandingPage />);
    expect(screen.getByTestId('landing-page')).toBeDefined();
    // This should fail initially because the shell has a different headline
    expect(screen.getByText(/Smart Legal Help, Powered by AI/i)).toBeDefined();
  });

  it('contains links to features and how it works', () => {
    render(<LandingPage />);
    expect(screen.getByText(/Features/i)).toBeDefined();
    expect(screen.getByText(/How it Works/i)).toBeDefined();
  });
});

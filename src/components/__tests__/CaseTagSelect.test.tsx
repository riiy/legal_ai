import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { CaseTagSelect } from '../CaseTagSelect';

class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}

global.ResizeObserver = ResizeObserverMock as any;

describe('CaseTagSelect', () => {
  const mockTags = [
    {
      name: 'Cat 1',
      children: [
        {
          name: 'Sub 1',
          children: [
            { name: 'Leaf 1', children: [] },
            { name: 'Leaf 2', children: [] }
          ]
        }
      ]
    },
    {
      name: 'Cat 2',
      children: [
        { name: 'Leaf 3', children: [] }
      ]
    }
  ];

  beforeEach(() => {
    global.fetch = vi.fn();
    vi.clearAllMocks();
  });

  it('fetches and displays flattened tags', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockTags,
    });

    render(<CaseTagSelect value={[]} onChange={() => {}} />);
    
    // The component should probably use a trigger like "Select expertise..."
    const trigger = screen.getByRole('combobox');
    fireEvent.click(trigger);

    await waitFor(() => {
      expect(screen.getByText('Cat 1 > Sub 1 > Leaf 1')).toBeDefined();
      expect(screen.getByText('Cat 1 > Sub 1 > Leaf 2')).toBeDefined();
      expect(screen.getByText('Cat 2 > Leaf 3')).toBeDefined();
    });
  });

  it('calls onChange with selected leaf values', async () => {
    (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockTags,
    });

    const handleChange = vi.fn();
    render(<CaseTagSelect value={[]} onChange={handleChange} />);
    
    fireEvent.click(screen.getByRole('combobox'));

    await waitFor(() => {
      const option = screen.getByText('Cat 1 > Sub 1 > Leaf 1');
      fireEvent.click(option);
    });

    expect(handleChange).toHaveBeenCalledWith(['Leaf 1']);
  });

  it('displays selected items as badges', async () => {
     (global.fetch as any).mockResolvedValue({
      ok: true,
      json: async () => mockTags,
    });

    render(<CaseTagSelect value={['Leaf 1', 'Leaf 3']} onChange={() => {}} />);
    
    expect(screen.getByText('Leaf 1')).toBeDefined();
    expect(screen.getByText('Leaf 3')).toBeDefined();
  });
});

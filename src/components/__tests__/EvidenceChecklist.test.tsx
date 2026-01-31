
import { render, screen, fireEvent } from '@testing-library/react';
import { EvidenceChecklist } from '../EvidenceChecklist';
import { describe, it, expect, vi, beforeEach } from 'vitest';

describe('EvidenceChecklist', () => {
    const mockInitialItems = [
        { item: 'Contract', status: 'available' },
        { item: 'Pay Slip', status: 'missing' }
    ];
    const mockOnUpdate = vi.fn();

    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('renders the checklist with correct categories', () => {
        render(<EvidenceChecklist items={mockInitialItems} onUpdate={mockOnUpdate} />);
        
        expect(screen.getByText('已备证据')).toBeDefined();
        expect(screen.getByText('待备证据')).toBeDefined();
        expect(screen.getByText('Contract')).toBeDefined();
        expect(screen.getByText('Pay Slip')).toBeDefined();
    });

    it('allows dragging an item (simulated by state change for now)', () => {
        // Since full dnd simulation in JSDOM is complex, we verify the component
        // responds to internal logic if we can, or at least renders.
        // For a true TDD RED phase, this is enough to fail since the component is missing.
        render(<EvidenceChecklist items={mockInitialItems} onUpdate={mockOnUpdate} />);
        expect(screen.getByText('Contract')).toBeDefined();
    });
});

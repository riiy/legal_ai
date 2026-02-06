
import { render, screen, fireEvent } from '@testing-library/react';
import { vi, describe, it, expect, beforeEach } from 'vitest';
import { MainApp } from '../MainApp';
import * as AuthContext from '../../contexts/AuthContext';
import * as UseCases from '../../hooks/useCases';

// Mock dependencies
vi.mock('../../contexts/AuthContext', () => ({
    useAuth: vi.fn(),
}));

vi.mock('../../hooks/useCases', () => ({
    useCases: vi.fn(),
}));

// Mock child components
vi.mock('../AppHeader', () => ({
    AppHeader: ({ onShowProfile }: any) => (
        <div data-testid="app-header">
            <button onClick={onShowProfile}>Show Profile</button>
        </div>
    ),
}));

vi.mock('../StepIndicator', () => ({
    StepIndicator: ({ currentStep }: any) => <div data-testid="step-indicator">Step: {currentStep}</div>,
}));

vi.mock('../ProblemDescription', () => ({
    ProblemDescription: () => <div data-testid="step-1">Problem Description</div>,
}));

vi.mock('../EvidenceSubmission', () => ({
    EvidenceSubmission: () => <div data-testid="step-2">Evidence Submission</div>,
}));

vi.mock('../CaseAnalysis', () => ({
    CaseAnalysis: () => <div data-testid="step-3">Case Analysis</div>,
}));

vi.mock('../LawyerRecommendation', () => ({
    LawyerRecommendation: () => <div data-testid="step-4">Lawyer Recommendation</div>,
}));

vi.mock('../UserProfile', () => ({
    UserProfile: ({ onLoadCase }: any) => (
        <div data-testid="user-profile">
            <button
                data-testid="load-case-btn"
                onClick={() => onLoadCase({
                    id: '123',
                    conversation: [],
                    evidence: [],
                    analysis: { winRate: 80, summary: 'test', verdict: 'test' }
                })}
            >
                Load Analyzed Case
            </button>
            <button
                data-testid="load-draft-btn"
                onClick={() => onLoadCase({
                    id: '124',
                    conversation: [{ role: 'user', content: 'hi' }],
                    evidence: [],
                })}
            >
                Load Draft Case
            </button>
        </div>
    ),
}));

describe('MainApp Navigation', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        (AuthContext.useAuth as any).mockReturnValue({
            user: { name: 'Test User' },
            logout: vi.fn(),
        });
        (UseCases.useCases as any).mockReturnValue({
            cases: [],
            saveCase: vi.fn(),
            deleteCase: vi.fn(),
            isLoading: false,
        });
    });

    it('navigates to Case Analysis (Step 3) when loading a case with analysis', async () => {
        render(<MainApp />);

        // 1. Open Profile
        fireEvent.click(screen.getByText('Show Profile'));
        expect(screen.getByTestId('user-profile')).toBeDefined();

        // 2. Load Case with Analysis
        fireEvent.click(screen.getByTestId('load-case-btn'));

        // 3. Verify we are on Step 3
        expect(screen.queryByTestId('user-profile')).toBeNull(); // Should close profile
        expect(screen.getByTestId('step-3')).toBeDefined();
        expect(screen.getByText('Step: 3')).toBeDefined();
    });

    it('navigates to Evidence Submission (Step 2) when loading a draft case', async () => {
        render(<MainApp />);

        // 1. Open Profile
        fireEvent.click(screen.getByText('Show Profile'));

        // 2. Load Draft Case
        fireEvent.click(screen.getByTestId('load-draft-btn'));

        // 3. Verify we are on Step 2
        expect(screen.getByTestId('step-2')).toBeDefined();
        expect(screen.getByText('Step: 2')).toBeDefined();
    });
});

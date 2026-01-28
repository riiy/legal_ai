import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { VoiceInputModal } from '../VoiceInputModal';

// Mock Lucide React
vi.mock('lucide-react', () => ({
  Mic: () => <div data-testid="mic-icon" />,
  MicOff: () => <div data-testid="micoff-icon" />,
  Square: () => <div data-testid="square-icon" />,
  X: () => <div data-testid="x-icon" />,
  XIcon: () => <div data-testid="xicon-icon" />,
}));

describe('VoiceInputModal', () => {
  const defaultProps = {
    isOpen: true,
    onClose: vi.fn(),
    transcript: '',
    interimTranscript: '',
    isRecording: true,
    onStopRecording: vi.fn(),
  };

  it('renders correctly when open', () => {
    render(<VoiceInputModal {...defaultProps} />);
    expect(screen.getByText('正在聆听...')).toBeDefined();
    expect(screen.getByTestId('square-icon')).toBeDefined();
  });

  it('displays transcript and interim transcript', () => {
    render(
      <VoiceInputModal
        {...defaultProps}
        transcript="Hello"
        interimTranscript=" world"
      />
    );
    expect(screen.getByText(/Hello/)).toBeDefined();
    expect(screen.getByText(/world/)).toBeDefined();
  });

  it('calls onStopRecording when stop button is clicked', () => {
    render(<VoiceInputModal {...defaultProps} />);
    const stopButton = screen.getByRole('button', { name: /停止/i });
    fireEvent.click(stopButton);
    expect(defaultProps.onStopRecording).toHaveBeenCalled();
  });

  it('calls onClose when closed via onOpenChange', () => {
    // We can't easily trigger Radix UI's internal onOpenChange, 
    // but we can test if it's passed correctly to Dialog.
    // However, for coverage, we can try to find a way to trigger it.
    // Since we are mocking Dialog partially or using the real one, 
    // let's try to simulate clicking the close button if it exists.
    render(<VoiceInputModal {...defaultProps} />);
    const closeButton = screen.getByRole('button', { name: /close/i });
    fireEvent.click(closeButton);
    expect(defaultProps.onClose).toHaveBeenCalled();
  });
});

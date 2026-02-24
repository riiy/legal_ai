import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { ChatThread } from '../../components/shared/ChatThread';
import type { MessageData } from '../../types/messaging';

describe('ChatThread', () => {
  const mockOnSend = vi.fn();
  const mockOnUpload = vi.fn();
  const mockOnMarkAsRead = vi.fn();
  const mockOnBack = vi.fn();

  const mockMessages: MessageData[] = [
    {
      id: 'msg-1',
      conversationId: 'conv-1',
      senderId: 'user-1',
      senderType: 'user',
      senderName: 'Test User',
      content: 'Hello there!',
      messageType: 'text',
      status: 'read',
      createdAt: '2023-01-01T10:00:00Z',
    },
    {
      id: 'msg-2',
      conversationId: 'conv-1',
      senderId: 'lawyer-1',
      senderType: 'lawyer',
      senderName: 'Test Lawyer',
      content: 'Hi, how can I help?',
      messageType: 'text',
      status: 'delivered',
      createdAt: '2023-01-01T10:05:00Z',
    },
    {
      id: 'msg-3',
      conversationId: 'conv-1',
      senderId: 'user-1',
      senderType: 'user',
      senderName: 'Test User',
      content: '',
      messageType: 'image',
      attachmentUrl: '/path/to/image.jpg',
      attachmentName: 'image.jpg',
      attachmentSize: 1024,
      status: 'delivered',
      createdAt: '2023-01-01T10:10:00Z',
    },
  ];

  beforeEach(() => {
    vi.clearAllMocks();

    // Mock scrollIntoView
    window.HTMLElement.prototype.scrollIntoView = vi.fn();
  });

  const defaultProps = {
    messages: mockMessages,
    isLoading: false,
    currentUserId: 'user-1',
    currentUserType: 'user' as const,
    partnerName: 'Test Lawyer',
    onSend: mockOnSend,
    onUpload: mockOnUpload,
    onMarkAsRead: mockOnMarkAsRead,
    onBack: mockOnBack,
  };

  it('renders loading state', () => {
    render(<ChatThread {...defaultProps} isLoading={true} />);
    // Testing loader presence indirectly by absence of Header info
    expect(screen.queryByText('Test Lawyer')).toBeNull();
  });

  it('renders messages correctly', () => {
    render(<ChatThread {...defaultProps} />);

    // Header
    expect(screen.getAllByText('Test Lawyer').length).toBeGreaterThan(0);

    // Messages
    expect(screen.getByText('Hello there!')).toBeDefined();
    expect(screen.getByText('Hi, how can I help?')).toBeDefined();

    // the image attachment uses an alt tag
    const img = screen.getByAltText('image.jpg');
    expect(img).toBeDefined();
    expect(img.getAttribute('src')).toContain('/path/to/image.jpg');
  });

  it('calls onMarkAsRead on mount if there are messages', () => {
    render(<ChatThread {...defaultProps} />);
    expect(mockOnMarkAsRead).toHaveBeenCalled();
  });

  it('handles sending a text message', async () => {
    mockOnSend.mockResolvedValueOnce(true);
    render(<ChatThread {...defaultProps} />);

    const input = screen.getByPlaceholderText('输入消息...');
    fireEvent.change(input, { target: { value: 'New message' } });

    const sendButton = screen.getAllByRole('button')[2]; // Back btn, attach btn, send btn
    // Or we could trigger Enter key
    fireEvent.keyDown(input, { key: 'Enter', code: 'Enter', charCode: 13 });

    expect(mockOnSend).toHaveBeenCalledWith('New message');
  });

  it('handles file upload', async () => {
    mockOnUpload.mockResolvedValueOnce(true);
    render(<ChatThread {...defaultProps} />);

    // We cannot easily test clicking the file button directly without a label,
    // but we can find the hidden input of type file
    const fileInput = document.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement;
    expect(fileInput).not.toBeNull();

    const file = new File(['test'], 'test.png', { type: 'image/png' });
    fireEvent.change(fileInput, { target: { files: [file] } });

    await waitFor(() => {
      expect(mockOnUpload).toHaveBeenCalledWith(file);
    });
  });

  it('handles back button', () => {
    render(<ChatThread {...defaultProps} />);

    // ArrowLeft button is the first button in header
    const backBtn = screen.getAllByRole('button')[0];
    fireEvent.click(backBtn);

    expect(mockOnBack).toHaveBeenCalled();
  });
});

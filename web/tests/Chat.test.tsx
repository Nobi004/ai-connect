import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import Chat from '../src/chat/Chat'

vi.mock('@tensorpass/aiconnect-react', () => ({
  useAiChat: vi.fn(),
  ConnectButton: () => <div data-testid="connect-button">Connect</div>,
}))

import { useAiChat } from '@tensorpass/aiconnect-react'

const mockUseAiChat = useAiChat as unknown as ReturnType<typeof vi.fn>

beforeEach(() => {
  vi.clearAllMocks()
})

function renderChat(connected: boolean, busy: boolean) {
  mockUseAiChat.mockReturnValue({
    turns: [],
    send: vi.fn(),
    stop: vi.fn(),
    dropFailedTurn: vi.fn(),
    error: null,
    busy,
    connected,
  })
  return render(<Chat />)
}

describe('Chat', () => {
  it('shows ConnectButton when disconnected and not busy', () => {
    renderChat(false, false)
    expect(screen.getByTestId('connect-button')).toBeInTheDocument()
    expect(screen.queryByPlaceholderText('Ask a question')).not.toBeInTheDocument()
  })

  it('shows question box when connected and not busy', () => {
    renderChat(true, false)
    expect(screen.getByPlaceholderText('Ask a question')).toBeInTheDocument()
    expect(screen.queryByTestId('connect-button')).not.toBeInTheDocument()
  })
})

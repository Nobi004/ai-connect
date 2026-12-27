import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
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

function renderChat({ connected = false, answering = false, free = null as object | null } = {}) {
  const send = vi.fn()
  mockUseAiChat.mockReturnValue({
    turns: [],
    send,
    stop: vi.fn(),
    dropFailedTurn: vi.fn(),
    error: null,
    busy: false,
    connected,
    answering,
    free,
  })
  render(<Chat />)
  return send
}

const STARTER = 'Which forms are invoices?'

describe('Chat', () => {
  it('shows ConnectButton when nothing can answer', () => {
    renderChat()
    expect(screen.getByTestId('connect-button')).toBeInTheDocument()
    expect(screen.queryByPlaceholderText('Ask a question')).not.toBeInTheDocument()
  })

  it('shows the question box for free answers without a connection', () => {
    renderChat({ answering: true, free: { left: 2 } })
    expect(screen.getByPlaceholderText('Ask a question')).toBeInTheDocument()
    expect(screen.queryByTestId('connect-button')).not.toBeInTheDocument()
    expect(screen.getByText('2 free answers left')).toBeInTheDocument()
  })

  it('asks to connect once the free answers are used up', () => {
    renderChat({ free: { left: 0, ended: 'free_used' } })
    expect(screen.getByText(/Free answers used up/)).toBeInTheDocument()
    expect(screen.getByTestId('connect-button')).toBeInTheDocument()
    expect(screen.queryByText(/free answers left/)).not.toBeInTheDocument()
  })

  it('sends a starter question only when something can answer', () => {
    const send = renderChat({ answering: true })
    fireEvent.click(screen.getByText(STARTER))
    expect(send).toHaveBeenCalledWith(STARTER)
  })

  it('does not send a starter question when nothing can answer', () => {
    const send = renderChat()
    fireEvent.click(screen.getByText(STARTER))
    expect(send).not.toHaveBeenCalled()
  })
})

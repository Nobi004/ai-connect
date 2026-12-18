import { describe, it, expect } from 'vitest'
import { runConversation } from '@tensorpass/aiconnect'
import type {
  ChatMessage,
  FinishReason,
  ProviderSession,
  ToolDefinition,
  ToolSource,
} from '@tensorpass/aiconnect'

// A fake tool source: list_forms returns one form.
const listFormsTool: ToolDefinition = {
  name: 'list_forms',
  description: 'Lists forms.',
  inputSchema: {},
  annotations: { readOnlyHint: true, openWorldHint: false },
}

const fakeTools: ToolSource = {
  listTools: async () => [listFormsTool],
  callTool: async (name) => {
    if (name === 'list_forms') {
      return '{"forms": [{"id": "form-01"}]}'
    }
    throw new Error('unexpected tool ' + name)
  },
}

// A fake model session: first it calls list_forms, then answers.
let firstResponse = true
const session: ProviderSession = {
  providerId: 'fake',
  model: 'fake',
  chat: async () => {
    if (firstResponse) {
      firstResponse = false
      return {
        message: {
          role: 'assistant',
          content: '',
          toolCalls: [{ id: 'call-1', name: 'list_forms', arguments: {} }],
        },
        finishReason: 'toolCalls' as FinishReason,
        model: 'fake',
      }
    }
    return {
      message: { role: 'assistant', content: 'There is one form.' },
      finishReason: 'stop' as FinishReason,
      model: 'fake',
    }
  },
}

describe('runConversation tool loop', () => {
  it('calls a tool and returns the model answer', async () => {
    const messages: ChatMessage[] = await runConversation({
      session,
      messages: [],
      tools: fakeTools,
    })

    const toolMsg = messages.find((m) => m.role === 'tool')
    expect(toolMsg).toBeDefined()
    if (toolMsg?.role === 'tool') {
      expect(toolMsg.name).toBe('list_forms')
      expect(JSON.stringify(toolMsg.content)).toContain('form-01')
    }
    const last = messages[messages.length - 1]
    expect(last?.role).toBe('assistant')
    if (last?.role === 'assistant') {
      expect(last.content).toBe('There is one form.')
    }
  })
})

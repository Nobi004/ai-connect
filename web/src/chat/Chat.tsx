import { useState } from 'react'
import { McpToolSource } from '@tensorpass/aiconnect'
import { useAiChat, ConnectButton } from '@tensorpass/aiconnect-react'
import { SYSTEM_PROMPT } from '../lib/systemPrompt'
import { APPROVAL_SETTING } from '../lib/approval'
import ToolCard from './ToolCard'
import ApprovalCard from './ApprovalCard'

// Created once per page so the connection stays open.
const tools = new McpToolSource('/api/mcp', 'FormDesk')

export default function Chat() {
  const { turns, send, stop, dropFailedTurn, error, busy, connected } = useAiChat({
    system: SYSTEM_PROMPT,
    tools,
    approval: APPROVAL_SETTING,
  })
  const [question, setQuestion] = useState('')

  return (
    <div className="chat">
      <h2>FormDesk chat</h2>
      <div className="turns">
        {turns.map((turn, index) => (
          <div key={index} className="turn">
            <p className="turn-question">{turn.question}</p>
            <p className="turn-answer">{turn.answer}</p>
            {turn.tools.map((activity) => (
              <div key={activity.call.id}>
                {activity.approval && activity.approval.status === 'pending' ? (
                  <ApprovalCard activity={activity} />
                ) : (
                  <ToolCard activity={activity} />
                )}
              </div>
            ))}
          </div>
        ))}
      </div>
      {error && (
        <div className="chat-error">
          <p>{error}</p>
          <button type="button" onClick={dropFailedTurn}>Try again</button>
        </div>
      )}
      {!connected && !busy ? (
        <ConnectButton />
      ) : (
        <form
          className="composer"
          onSubmit={(e) => {
            e.preventDefault()
            if (question.trim()) {
              send(question.trim())
              setQuestion('')
            }
          }}
        >
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question"
            disabled={!connected}
          />
          {connected && <button type="submit">Send</button>}
          <button type="button" onClick={stop} disabled={!busy}>
            Stop
          </button>
        </form>
      )}
    </div>
  )
}

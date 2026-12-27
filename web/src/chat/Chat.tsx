import { useState } from 'react'
import { McpToolSource } from '@tensorpass/aiconnect'
import { useAiChat, ConnectButton } from '@tensorpass/aiconnect-react'
import { SYSTEM_PROMPT } from '../lib/systemPrompt'
import { APPROVAL_SETTING } from '../lib/approval'
import ToolCard from './ToolCard'
import ApprovalCard from './ApprovalCard'

// Created once per page so the connection stays open.
const tools = new McpToolSource('/api/mcp', 'FormDesk')

const STARTER_QUESTIONS = [
  "What's the policy number on form 3?",
  'Which forms are invoices?',
  "What's the date of loss on form 1?",
]

export default function Chat() {
  // `answering` is true with a wallet, an account or free answers left; `connected` misses the last one.
  const { turns, send, stop, dropFailedTurn, error, busy, answering, free } = useAiChat({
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
      {turns.length === 0 && (
        <div className="starters">
          {STARTER_QUESTIONS.map((starter) => (
            <button
              key={starter}
              type="button"
              disabled={busy}
              onClick={() => {
                if (answering) send(starter)
              }}
            >
              {starter}
            </button>
          ))}
        </div>
      )}
      {/* Stay on the composer while busy, so Stop remains after the last free answer is taken. */}
      {!answering && !busy ? (
        <>
          {free?.ended && <p className="free-note">Free answers used up. Connect your own AI to keep going.</p>}
          <ConnectButton />
        </>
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
            disabled={!answering}
          />
          {answering && <button type="submit">Send</button>}
          <button type="button" onClick={stop} disabled={!busy}>
            Stop
          </button>
        </form>
      )}
      {typeof free?.left === 'number' && !free.ended && (
        <p className="free-note">
          {free.left} free {free.left === 1 ? 'answer' : 'answers'} left
        </p>
      )}
    </div>
  )
}

import { useState } from 'react'
import { McpToolSource } from '@tensorpass/aiconnect'
import { useAiChat } from '@tensorpass/aiconnect-react'
import { SYSTEM_PROMPT } from '../lib/systemPrompt'
import ToolCard from './ToolCard'

// Created once per page so the connection stays open.
const tools = new McpToolSource('/api/mcp', 'FormDesk')

export default function Chat() {
  const { turns, send, stop, dropFailedTurn, error } = useAiChat({ system: SYSTEM_PROMPT, tools })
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
              <ToolCard key={activity.call.id} activity={activity} />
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
        />
        <button type="submit">Send</button>
        <button type="button" onClick={stop}>Stop</button>
      </form>
    </div>
  )
}

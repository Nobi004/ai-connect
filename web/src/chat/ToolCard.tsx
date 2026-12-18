import { useEffect, useState } from 'react'
import type { ToolActivity } from '@tensorpass/aiconnect-react'
import { plainToolName } from '../lib/toolLabels'

interface ToolCardProps {
  activity: ToolActivity
}

// Counts up each second while the tool is still running.
function RunningTimer() {
  const [elapsed, setElapsed] = useState(0)
  useEffect(() => {
    const t = setInterval(() => setElapsed((s) => s + 1), 1000)
    return () => clearInterval(t)
  }, [])
  return <span>{elapsed}s</span>
}

// Tool results arrive as text; try to read them as JSON.
function ResultTable({ result }: { result: string }) {
  let data: Record<string, unknown> | null = null
  try {
    const parsed: unknown = JSON.parse(result)
    if (typeof parsed === 'object' && parsed !== null) {
      data = parsed as Record<string, unknown>
    }
  } catch {
    // Not JSON: show the raw text.
  }
  if (!data) {
    return <p>{result}</p>
  }
  // Prefer the "fields" object when the tool returned one (e.g. extract_fields).
  const fields =
    data.fields && typeof data.fields === 'object'
      ? (data.fields as Record<string, unknown>)
      : data
  return (
    <table className="tool-card-fields">
      <thead>
        <tr>
          <th>Field</th>
          <th>Value</th>
        </tr>
      </thead>
      <tbody>
        {Object.entries(fields).map(([field, value]) => (
          <tr key={field}>
            <td>{field}</td>
            <td>{typeof value === 'object' ? JSON.stringify(value) : String(value)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export default function ToolCard({ activity }: ToolCardProps) {
  const { call, result } = activity
  const approvalStatus = activity.approval?.status
  // A call the visitor declined on its approval card never runs.
  if (result === null && (approvalStatus === 'declined' || approvalStatus === 'blocked')) {
    return (
      <div className="tool-card">
        <p className="tool-card-name">{plainToolName(call.name)}</p>
        <p className="tool-card-running">Declined</p>
      </div>
    )
  }
  const running = result === null
  return (
    <div className="tool-card">
      <p className="tool-card-name">{plainToolName(call.name)}</p>
      {running ? (
        <p className="tool-card-running">
          Working… <RunningTimer />
        </p>
      ) : (
        result !== null && <ResultTable result={result} />
      )}
    </div>
  )
}

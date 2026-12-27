import { useEffect, useState } from 'react'
import type { ToolActivity } from '@tensorpass/aiconnect-react'
import { plainToolName } from '../lib/toolLabels'
import { EXTRACTED_FIELDS, fieldLabel } from '../lib/fieldLabels'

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

// One table cell. Extracted values come as {value, confidence}.
function FieldValue({ value }: { value: unknown }) {
  if (value === null || value === undefined) {
    return <span className="muted">not found</span>
  }
  if (typeof value === 'object' && 'value' in value && 'confidence' in value) {
    if (value.value === null) return <span className="muted">not found</span>
    return (
      <>
        {String(value.value)} <span className="muted">({Math.round(Number(value.confidence) * 100)}%)</span>
      </>
    )
  }
  return <>{typeof value === 'object' ? JSON.stringify(value) : String(value)}</>
}

function FormsTable({ forms }: { forms: { id: string; type: string; pages: number }[] }) {
  return (
    <table className="tool-card-fields">
      <thead>
        <tr>
          <th>Id</th>
          <th>Type</th>
          <th>Pages</th>
        </tr>
      </thead>
      <tbody>
        {forms.map((form) => (
          <tr key={form.id}>
            <td>{form.id}</td>
            <td>{form.type}</td>
            <td>{form.pages}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

// Tool results arrive as text; try to read them as JSON.
function ResultTable({ tool, result }: { tool: string; result: string }) {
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
  if (tool === 'list_forms' && Array.isArray(data.forms)) {
    return <FormsTable forms={data.forms} />
  }
  // Prefer the "fields" object when the tool returned one (e.g. extract_fields).
  const fields =
    data.fields && typeof data.fields === 'object'
      ? (data.fields as Record<string, unknown>)
      : data
  // The server leaves out fields its rules did not match, so add them back as "not found".
  const names = Object.keys(fields)
  if (tool === 'extract_fields' && data.fields) {
    names.push(...EXTRACTED_FIELDS.filter((name) => !(name in fields)))
  }
  return (
    <table className="tool-card-fields">
      <thead>
        <tr>
          <th>Field</th>
          <th>Value</th>
        </tr>
      </thead>
      <tbody>
        {names.map((name) => (
          <tr key={name}>
            <td>{fieldLabel(name)}</td>
            <td>
              <FieldValue value={fields[name]} />
            </td>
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
        result !== null && <ResultTable tool={call.name} result={result} />
      )}
    </div>
  )
}

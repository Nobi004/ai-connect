import type { ToolActivity } from '@tensorpass/aiconnect-react'

interface ApprovalCardProps {
  activity: ToolActivity
}

// Shows a tool call the approval policy held back: the fields it
// would write, and Approve/Decline, which call the activity's decide.
export default function ApprovalCard({ activity }: ApprovalCardProps) {
  const approval = activity.approval
  if (!approval || approval.status !== 'pending') {
    return null
  }
  // save_claim_record carries its fields in the call arguments.
  const args = activity.call.arguments
  const fields =
    args.fields && typeof args.fields === 'object'
      ? (args.fields as Record<string, unknown>)
      : null
  return (
    <div className="approval-card">
      <p className="approval-card-name">{activity.call.name}</p>
      {fields &&
        Object.entries(fields).map(([field, value]) => (
          <p key={field} className="approval-card-field">
            {field}: {String(value)}
          </p>
        ))}
      <div>
        <button
          type="button"
          onClick={() => activity.decide?.('approve')}
        >
          Approve
        </button>
        <button
          type="button"
          onClick={() => activity.decide?.('decline')}
        >
          Decline
        </button>
      </div>
    </div>
  )
}

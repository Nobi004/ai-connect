import { describe, it, expect } from 'vitest'
import { approvalPolicyOf, decideApproval } from '@tensorpass/aiconnect'
import { APPROVAL_SETTING } from '../src/lib/approval'

const policy = approvalPolicyOf(APPROVAL_SETTING)

const readOnlyTool = {
  name: 'list_forms',
  description: 'Lists forms.',
  inputSchema: {},
  annotations: { readOnlyHint: true, openWorldHint: false },
}

const writeTool = {
  name: 'save_claim_record',
  description: 'Saves a record.',
  inputSchema: {},
  annotations: { readOnlyHint: false, openWorldHint: false },
}

function decide(name: string, arguments_: Record<string, unknown>) {
  return decideApproval({
    call: { id: '1', name, arguments: arguments_ },
    tool: name === 'save_claim_record' ? writeTool : readOnlyTool,
    policy,
    approvedKinds: new Set(),
    changesData: false,
  })
}

describe('approval policy', () => {
  it('holds save_claim_record back for a rule', () => {
    const d = decide('save_claim_record', { form_id: 'form-01', fields: {} })
    expect(d.verdict).toBe('ask')
    expect(d.reason).toBe('rule')
  })

  it('lets read-only tools run without a card', () => {
    const d = decide('list_forms', {})
    expect(d.verdict).toBe('run')
    expect(d.reason).toBe('readOnly')
  })
})

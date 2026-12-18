import { describe, it, expect } from 'vitest'
import { TOOL_LABELS, plainToolName } from '../src/lib/toolLabels'

describe('toolLabels', () => {
  it('maps every tool name', () => {
    for (const name of ['list_forms', 'extract_fields', 'search_forms', 'get_claim_record', 'save_claim_record']) {
      expect(TOOL_LABELS[name]).toBeTruthy()
    }
  })

  it('returns the name for unknown tools', () => {
    expect(plainToolName('unknown_tool')).toBe('unknown_tool')
  })
})

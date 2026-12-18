import { describe, it, expect } from 'vitest'
import { SYSTEM_PROMPT } from '../src/lib/systemPrompt'

describe('SYSTEM_PROMPT', () => {
  it('mentions list_forms, extract_fields and get_claim_record', () => {
    expect(SYSTEM_PROMPT).toContain('list_forms')
    expect(SYSTEM_PROMPT).toContain('extract_fields')
    expect(SYSTEM_PROMPT).toContain('get_claim_record')
  })
})

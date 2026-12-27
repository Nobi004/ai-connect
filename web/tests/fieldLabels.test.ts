import { describe, it, expect } from 'vitest'
import { fieldLabel } from '../src/lib/fieldLabels'

describe('fieldLabel', () => {
  it('uses the display name, or the raw key when there is none', () => {
    expect(fieldLabel('date_of_loss')).toBe('Date of loss')
    expect(fieldLabel('something_else')).toBe('something_else')
  })
})

import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import ToolCard from '../src/chat/ToolCard'
import type { ToolActivity } from '@tensorpass/aiconnect-react'

const running: ToolActivity = {
  call: { id: '1', name: 'extract_fields', arguments: { form_id: 'form-01' } },
  result: null,
}

const done: ToolActivity = {
  call: { id: '2', name: 'extract_fields', arguments: { form_id: 'form-01' } },
  result: JSON.stringify({
    form_id: 'form-01',
    pages: 2,
    fields: { policy_number: { value: 'CL-100', confidence: 0.9 } },
  }),
}

const declined: ToolActivity = {
  call: { id: '3', name: 'save_claim_record', arguments: { form_id: 'form-01' } },
  result: null,
  approval: { status: 'declined' },
}

describe('ToolCard', () => {
  it('shows the plain name and a working state while the result is null', () => {
    render(<ToolCard activity={running} />)
    expect(screen.getByText('extract fields from a form')).toBeInTheDocument()
    expect(screen.getByText(/Working…/)).toBeInTheDocument()
  })

  it('shows a fields table when the result is available', () => {
    render(<ToolCard activity={done} />)
    expect(screen.getByText('Policy number')).toBeInTheDocument()
    expect(screen.getByText(/CL-100/)).toBeInTheDocument()
  })

  it('shows a value with its confidence, and "not found" for null or missing fields', () => {
    const fields = { policy_number: { value: 'CL-55109', confidence: 0.9 }, amount: null }
    const { container } = render(<ToolCard activity={{ ...done, result: JSON.stringify({ fields }) }} />)
    expect(container).toHaveTextContent('CL-55109 (90%)')
    // amount is null and date_of_loss is missing.
    expect(screen.getAllByText('not found')).toHaveLength(2)
  })

  it('shows list_forms as a table', () => {
    const activity: ToolActivity = {
      call: { id: '4', name: 'list_forms', arguments: {} },
      result: JSON.stringify({ forms: [{ id: 'form-02', type: 'invoice', pages: 2 }] }),
    }
    render(<ToolCard activity={activity} />)
    expect(screen.getByRole('cell', { name: 'form-02' })).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'invoice' })).toBeInTheDocument()
  })

  it('shows Declined for a call the visitor declined', () => {
    render(<ToolCard activity={declined} />)
    expect(screen.getByText('save a claim record')).toBeInTheDocument()
    expect(screen.getByText('Declined')).toBeInTheDocument()
  })
})

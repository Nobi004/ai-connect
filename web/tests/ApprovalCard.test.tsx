import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import ApprovalCard from '../src/chat/ApprovalCard'
import type { ToolActivity } from '@tensorpass/aiconnect-react'

const decide = vi.fn()

const activity: ToolActivity = {
  call: {
    id: '1',
    name: 'save_claim_record',
    arguments: { form_id: 'form-01', fields: { policy_number: 'CL-100' } },
  },
  result: null,
  approval: { status: 'pending' },
  decide,
}

describe('ApprovalCard', () => {
  it('lists the fields of the held-back call', () => {
    render(<ApprovalCard activity={activity} />)
    expect(screen.getByText('save_claim_record')).toBeInTheDocument()
    expect(screen.getByText('policy_number: CL-100')).toBeInTheDocument()
  })

  it('calls decide with approve or decline', () => {
    render(<ApprovalCard activity={activity} />)
    fireEvent.click(screen.getByText('Approve'))
    expect(decide).toHaveBeenCalledWith('approve')
    fireEvent.click(screen.getByText('Decline'))
    expect(decide).toHaveBeenCalledWith('decline')
  })

  it('renders nothing without a pending approval', () => {
    const done: ToolActivity = {
      call: { id: '2', name: 'list_forms', arguments: {} },
      result: '{}',
    }
    const { container } = render(<ApprovalCard activity={done} />)
    expect(container).toBeEmptyDOMElement()
  })
})

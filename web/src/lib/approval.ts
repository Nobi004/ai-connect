import type { ApprovalSetting } from '@tensorpass/aiconnect'

// Ask-mode policy: save_claim_record needs a visitor decision,
// the read-only tools run without a card.
export const APPROVAL_SETTING: ApprovalSetting = {
  mode: 'ask',
  rules: [{ tool: 'save_claim_record', effect: 'ask' }],
}

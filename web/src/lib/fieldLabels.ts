// Display names only; the tools and saved records keep the raw keys.
const FIELD_LABELS: Record<string, string> = {
  policy_number: 'Policy number',
  date_of_loss: 'Date of loss',
  amount: 'Amount',
}

// The fields the server's rules look for (server/formdesk/rules.py).
export const EXTRACTED_FIELDS = Object.keys(FIELD_LABELS)

export function fieldLabel(key: string): string {
  return FIELD_LABELS[key] ?? key
}

// Plain words for each tool name, used on the tool cards.
export const TOOL_LABELS: Record<string, string> = {
  list_forms: 'list the forms',
  extract_fields: 'extract fields from a form',
  search_forms: 'search forms',
  get_claim_record: 'get a saved claim record',
  save_claim_record: 'save a claim record',
}

export function plainToolName(name: string): string {
  return TOOL_LABELS[name] ?? name
}

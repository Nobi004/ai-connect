# FormDesk: plan

FormDesk is a demo for TensorPass's open source SDK **AI Connect**
(github.com/tensorpass/aiconnect, npm `@tensorpass/aiconnect` and `@tensorpass/aiconnect-react`).

A visitor opens the page, connects their own AI (ChatGPT, Claude or Gemini) through AI Wallet,
and asks questions about scanned forms, like "What's the policy number on the Rahman claim form?"
or "Save the claim from form 3". The site holds no AI key and pays nothing for the AI.

## How one question runs

1. The React page sends the question to the visitor's AI through AI Connect, with the tools it
   read from FormDesk's Python MCP server.
2. The model calls `extract_fields` on a scanned form. OCR plus rules takes 30 to 120 seconds, so
   the tool sends a progress message every 15 seconds and the SDK doesn't cancel it at 60.
3. The page shows a tool card with a running timer while the answer streams in.
4. When the visitor asks to save, the model calls `save_claim_record`. An approval card shows the
   exact fields, and the record is written only after Approve.
5. If the page closes mid-save, the model is told the outcome is unknown, calls `get_claim_record`
   first, and the server never writes the same form twice.

## Tools

| Tool | What it does | Read-only | Why |
|---|---|---|---|
| `list_forms` | Lists sample forms with id, type, page count | Yes | Gives the model valid ids |
| `extract_fields(form_id)` | OCR plus rules on one form, named fields with a confidence each, cached | Yes | Long tool with progress |
| `search_forms(query)` | Keyword search over extracted text, top 5 snippets | Yes | Small RAG |
| `get_claim_record(form_id)` | Saved record for a form, or says none exists | Yes | Check before a retry |
| `save_claim_record(form_id, fields)` | One record per form; a repeat returns the saved one with `already_saved: true` | No | Approval and run-once |

All tools: clear description, bounded inputs, annotations (`readOnlyHint`, `openWorldHint: false`).

**Data rule:** only synthetic forms made by our own script. Fake names and numbers.
Never ACORD forms, never real or client data.

## Scope

In: Python MCP server with the 5 tools; progress on `extract_fields`; React + Vite + TypeScript page
with `useAiChat` and own tool cards; tool approval in `ask` mode with a rule on `save_claim_record`;
run-once save checked on the server; Vitest for the page and pytest for the server; one origin
(FastAPI serves the built page and mounts MCP at `/api/mcp`); README with a how-it-works diagram.

Out: visitor uploads, MCP tasks (mention as next step), auth or accounts, a real database
(SQLite is enough), theming beyond default `--aic-*` tokens, mobile polish, custom domain.

## Day by day

### Day 1: Python MCP server
- `server/` with uv, Python 3.12, official `mcp` SDK, FastAPI, pytesseract, Pillow.
- `scripts/make_forms.py`: 5 synthetic scanned forms (claims and invoices, 2 to 4 pages, slight
  rotation and noise) into `server/forms/`.
- The 5 tools with descriptions, bounded inputs and annotations.
- `extract_fields`: OCR page by page, report progress every 15 seconds and after each page,
  cache by form id, stop cleanly on cancellation.
- Serve MCP in stateless Streamable HTTP mode with event-stream answers (JSON answers drop
  progress), mounted at `/api/mcp` in FastAPI. Simple per-IP rate limit.
- Check with the MCP Inspector: list tools, call `extract_fields`, watch progress arrive.

### Day 2: React page
- `web/` with Vite, React 19, TypeScript strict; install `@tensorpass/aiconnect` and
  `@tensorpass/aiconnect-react`.
- `AiConnectProvider`, chat on `useAiChat` with `McpToolSource('/api/mcp', 'FormDesk')`,
  streaming answer, Stop button, Try again on a failed turn.
- Own card for each `turn.tools` entry: tool name in plain words, running timer while working,
  fields as a small table when done.
- Show which account answered, from the connection state.
- System prompt: use list_forms for ids, always extract before answering about a form, after an
  interrupted save call get_claim_record before saving again.
- Vite proxies `/api` to FastAPI in dev; FastAPI serves `web/dist` in production.

### Day 3: approval, run-once, tests
- Approval: `{ mode: 'ask', rules: [{ tool: 'save_claim_record', effect: 'ask' }] }` with an own
  approval card that lists the fields and calls the activity's `decide`.
- Run-once save on the server (`already_saved: true` on repeat).
- Tests from the test plan below. GitHub Actions: pytest, vitest, `tsc --noEmit`, lint on push.
- Stretch: a 6 page form so a call lasts over 60 seconds, and confirm it still returns.

### Day 4: ship
- One Dockerfile: Python, Tesseract, built web page, served by FastAPI on one origin (no CORS).
- Host on a free Docker host (Render or Hugging Face Spaces), not Vercel (it ends long calls).
  The host must keep a streaming request open 3+ minutes without buffering. Test one long call live.
- README: what it shows, mermaid diagram, run and test commands, manual test results,
  next steps (MCP tasks, uploads). Note that the first load can be slow on a free host.
- Record a 2 minute video.

## Test plan (about 20 tests)

Server (pytest, MCP Python client in memory):
- Each tool lists the right annotations and bounded input schema.
- `extract_fields` sends progress while it runs and returns fields with confidences (fake slow OCR).
- A cancelled `extract_fields` stops and keeps no half result.
- `save_claim_record` twice writes one record and returns `already_saved`.
- Bad form id, empty search, oversized query each return a clear message, not a crash.
- Rules extract policy number, date and amount from known OCR text.

Page (Vitest + Testing Library):
- Tool card shows working, done and error states; the timer runs while working.
- Approval card lists the fields and calls `decide` with approve or decline.
- Approval policy sends `save_claim_record` to the card and lets read-only tools through.
- A full tool loop with a fake model session using `runConversation`.
- `tsc --noEmit` strict and lint clean in CI.

Manual on the live link:
- One long call passes 60 seconds and returns.
- Stop during `extract_fields`, ask again: the model checks instead of repeating blindly.
- Close the tab during a save, reopen, save again: one record only.
- Same questions on two providers.

## 2 minute video
1. Connect with ChatGPT; page shows which account answers.
2. "What forms do you have?": `list_forms` runs with no approval card.
3. "What's the policy number and claim amount on form 3?": timer passes 60 seconds.
4. "Save the claim from form 3": approval card, Approve.
5. Save again: returns the saved record, no duplicate.
6. Switch to Claude or Gemini, same question, same tools work.
7. End on green CI and the repo link.

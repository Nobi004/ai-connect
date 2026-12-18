# FormDesk

A demo for TensorPass's open source SDK **AI Connect**
(github.com/tensorpass/aiconnect, npm `@tensorpass/aiconnect` and `@tensorpass/aiconnect-react`).

A visitor opens the page, connects their own AI (ChatGPT, Claude or Gemini) through AI
Wallet, and asks questions about scanned forms, like "What's the policy number on the
Rahman claim form?" or "Save the claim from form 3". The site holds no AI key and pays
nothing for the AI.

## What it shows

- A Python MCP server (FastAPI + official `mcp` SDK) with 5 tools: `list_forms`,
  `extract_fields`, `search_forms`, `get_claim_record` and `save_claim_record`.
- `extract_fields` OCRs one synthetic form page by page, applies the field rules, caches
  by form id, and reports progress every 15 seconds plus after each page.
- A React 19 + Vite + TypeScript page with `useAiChat`, `McpToolSource('/api/mcp')`,
  own tool cards (plain tool names, a running timer, a fields table when done) and an
  approval card for `save_claim_record` (ask mode, the card lists the fields and
  Approve/Decline call the activity's `decide`).
- Run-once saving: a repeat `save_claim_record` returns the saved record with
  `already_saved: true`.

## Architecture

```mermaid
flowchart TD
    V[Visitor] -->|opens page| W[React page<br/>useAiChat + McpToolSource]
    W -->|tools via /api/mcp| S[Python MCP server<br/>FastAPI + mcp SDK]
    S --> F[server/forms: synthetic forms only]
    S --> DB[(SQLite: claim records)]
    W -.->|approval card for save_claim_record| V
```

The MCP server is mounted at `/api/mcp` in FastAPI and also serves the built web page
from `web/dist` when it exists. In development, Vite proxies `/api` to FastAPI.

## Run and test

Server (from `server/`):

```bash
uv sync --extra dev
uv run pytest
```

Page (from `web/`):

```bash
npm ci
npx tsc --noEmit
npm test
npm run lint
```

Docker (from the repo root; builds the web page, installs Python 3.12 + Tesseract,
the server project and the synthetic forms, then serves page and MCP on one origin):

```bash
docker build -t formdesk .
docker run -p 8000:8000 formdesk
```

Manual test results: automated tests cover tool wiring, annotations, bounded inputs,
progress, cancellation, run-once save, rules and the page tests (tool cards, approval
card, approval policy, full tool loop with a fake model session). Live checks (connect
with ChatGPT, stop a long call, close the tab during a save, one long call over 60
seconds) still need the manual run on a live link.

## Next steps

- MCP tasks (mentioning as next step).
- Visitor uploads.
- Host on a free Docker host (Render or Hugging Face Spaces); the host must keep a
  streaming request open 3+ minutes without buffering. Note that the first load can
  be slow on a free host.
- Record a 2 minute video.

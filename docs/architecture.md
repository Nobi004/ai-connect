# Architecture

FormDesk is a single-origin demo: a React page talks to a Python MCP server over one
origin, with no CORS. The site holds no AI key — the visitor connects their own AI
(ChatGPT, Claude, or Gemini) through AI Connect / AI Wallet.

## Request flow

```mermaid
sequenceDiagram
    participant V as Visitor
    participant W as React page<br/>(useAiChat + McpToolSource)
    participant S as Python MCP server<br/>(FastAPI + mcp SDK)
    participant F as server/forms<br/>(synthetic forms only)
    participant DB as SQLite<br/>(claim records)

    V->>W: opens page
    W->>S: tools via /api/mcp
    S->>F: OCR + field rules (extract_fields)
    F-->>S: extracted fields + confidence
    S-->>W: tool result + progress
    W-->>V: streaming answer
    V->>W: save claim (approval card)
    W->>S: save_claim_record (after Approve)
    S->>DB: run-once write
    DB-->>S: record / already_saved
    S-->>W: saved record
    W-->>V: confirmation
```

## Components

| Component | Responsibility |
|-----------|--------------|
| React page (`web/src`) | Chat UI, own tool cards, approval card, `useAiChat`, `McpToolSource('/api/mcp')` |
| Python MCP server (`server/formdesk/server.py`) | 5 tool definitions, thin wiring to modules |
| catalog.py | Loads `forms/index.json`, validates form ids |
| extraction.py | Page loop, progress heartbeat, cancellation, cache |
| ocr.py | Tesseract wrapper, one page at a time |
| rules.py | Regex field rules and confidence scores |
| search.py | Keyword search over extracted text |
| store.py | SQLite, run-once save |
| ratelimit.py | Per-IP rate limit middleware |
| app.py | FastAPI: `/healthz` (status and live commit), mounts MCP at `/api/mcp`, serves `web/dist` |

## Deployment

- One origin (no CORS): FastAPI serves the built web page from `web/dist` and mounts the MCP server at `/api/mcp`.
- Stateless Streamable HTTP with event-stream answers (JSON answers drop progress).
- Deployed on Render free tier: `https://ai-connect-sv1w.onrender.com/`.
- A push to `main` runs the CI `test` job; if it passes, the `deploy` job calls a Render deploy hook (kept in the GitHub secret `RENDER_DEPLOY_HOOK_URL`). Render's Auto-Deploy is off.

## Data rule

Only synthetic forms made by our own script. Fake names and numbers. Never ACORD forms, never real or client data.

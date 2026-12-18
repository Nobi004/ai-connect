# Rules for this project

- Follow PLAN.md one day at a time. Stop at the end of each day for my review.
- I own this code and must explain every line in an interview. Keep files small and readable,
  explain each change briefly, and use only well-known packages.
- Never invent SDK APIs. If docs and installed types disagree, follow the types and tell me.
- Only synthetic forms made by our own script. Never ACORD forms, real data or client data.
- Don't push, deploy or create repos. I do those myself.

## Facts already checked (December 2026)

Python MCP SDK (`mcp>=2.3,<3`):
- FastMCP was renamed: `from mcp.server.mcpserver import MCPServer, Context`.
- Errors: `from mcp.server.mcpserver.exceptions import ToolError`. Annotations: `from mcp.types import ToolAnnotations`.
- Progress: `await ctx.report_progress(progress, total, message)`. Each value must be higher than
  the last one sent, so a heartbeat between pages needs a growing fraction
  (for example `pages_done + 1 - 0.5 ** beats`).
- HTTP app: `server.streamable_http_app(streamable_http_path=..., stateless_http=True, json_response=False)`.
  When mounted inside FastAPI, the parent app's lifespan must run `server.session_manager.run()`.
- Default host 127.0.0.1 turns on DNS-rebinding protection; set allowed hosts for deployment.
- In-process tests: `from mcp import Client`, `Client(server)`, `call_tool(..., progress_callback=cb)`.
- Run blocking OCR with `anyio.to_thread.run_sync(..., abandon_on_cancel=True)` so cancel works.
- Tesseract misreads labels (for example "Date. of loss", "Invoice -number"), so make label regexes
  tolerant of stray punctuation between words.

AI Connect (pin `@tensorpass/aiconnect` and `@tensorpass/aiconnect-react` to `0.1.24`):
- `McpToolSource` cancels a tool after 60 silent seconds; each progress message resets that timer.
- An interrupted call tells the model: "Tool error: This action was interrupted. Its outcome is unknown; check before doing it again."
- Tools with `readOnlyHint` run without an approval card.
- `useAiChat` returns `turns, send, stop, reset, dropFailedTurn, busy, error, connected`.
  Each tool activity has `call`, `result`, `approval`, `decide`.
- Styles: `import '@tensorpass/aiconnect-react/styles.css'`.

## Folder structure (keep to this)

```
formdesk-aiconnect/
├── .github/workflows/ci.yml   # pytest, vitest, tsc --noEmit, lint
├── server/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── formdesk/
│   │   ├── __init__.py
│   │   ├── app.py          # FastAPI: /healthz, mounts MCP at /api/mcp, serves web/dist
│   │   ├── config.py       # settings read from environment variables
│   │   ├── server.py       # MCP server and the 5 tool definitions (thin, calls modules below)
│   │   ├── catalog.py      # loads forms/index.json, validates form ids
│   │   ├── ocr.py          # Tesseract wrapper, one page at a time
│   │   ├── extraction.py   # page loop, progress heartbeat, cancellation, cache
│   │   ├── rules.py        # regex field rules and confidence scores
│   │   ├── search.py       # keyword search over extracted text
│   │   ├── store.py        # SQLite, run-once save
│   │   └── ratelimit.py    # per-IP limit middleware
│   ├── scripts/make_forms.py
│   └── tests/              # conftest.py + one test file per module
├── web/
│   ├── package.json, package-lock.json, index.html
│   ├── vite.config.ts, vitest.config.ts, tsconfig.json, eslint.config.js
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── chat/           # Chat.tsx, ToolCard.tsx, ApprovalCard.tsx
│   │   ├── lib/            # approval.ts, systemPrompt.ts, toolLabels.ts
│   │   └── styles.css
│   └── tests/              # setup.ts + one test file per component or lib file
├── docs/
│   ├── plan.md             # move PLAN.md here on Day 4
│   └── architecture.md     # mermaid diagram, request flow
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
├── AGENTS.md
├── LICENSE
└── README.md
```

Rules: server.py only wires tools to modules; logic lives in its own module with its own test file.
UI components never call the network directly; they get data from useAiChat.

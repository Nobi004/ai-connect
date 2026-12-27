# FormDesk

A demo for TensorPass's open source SDK **AI Connect**
(github.com/tensorpass/aiconnect, npm `@tensorpass/aiconnect` and `@tensorpass/aiconnect-react`).

A visitor opens the page, connects their own AI (ChatGPT, Claude or Gemini) through AI
Wallet, and asks questions about scanned forms, like "What's the policy number on the
Rahman claim form?" or "Save the claim from form 3". The site holds no AI key and pays
nothing for the AI.

**Try it:** https://ai-connect-sv1w.onrender.com/. With the site key set, visitors get 3
free answers in 24 hours with no install and no sign in, then can connect their own AI with
AI Wallet or OpenRouter.

Free answers go to TensorPass's free models, whose providers may train on what they receive.
That is fine here because every form is synthetic, but don't type anything private.

## Site key

`VITE_TENSORPASS_SITE_KEY` is the public TensorPass site key (starts with `tpk_`). When it
is empty there are no free answers and the page works without them.

- Local: copy `web/.env.example` to `web/.env.local` and fill it in.
- Render: add it under the service's *Environment*, then rebuild. The Dockerfile reads it
  at build time, and the server publishes it at `/.well-known/tensorpass-site.txt` so
  TensorPass Explore can list the site.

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

## Live demo

Deployed on Render (free tier):

```
https://ai-connect-sv1w.onrender.com/
```

Health check:

```
https://ai-connect-sv1w.onrender.com/healthz
```

Free web services spin down after 15 minutes without inbound traffic, so the first load after an idle period can be slow (about a minute cold start).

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
npm run build
```

CI (`.github/workflows/ci.yml`) runs these server and page commands on every pull
request and every push to `main`.

Docker (from the repo root; builds the web page, installs Python 3.12 + Tesseract,
the server project and the synthetic forms, then serves page and MCP on one origin):

```bash
docker build -t formdesk .
docker run -p 8000:8000 formdesk
```

### Deploy on Render (free)

The Dockerfile builds the web page with Node, installs Python 3.12 + Tesseract
and the server project in a `python:3.12-slim` stage, then starts uvicorn.
Deploys are triggered by CI, not by Render auto-deploy: when a push to `main`
passes the test job, the CI `deploy` job POSTs to a Render deploy hook, which
rebuilds and redeploys the service.

The service itself is a Render web service created in the dashboard (Docker,
Free plan, Dockerfile at the repo root). Then, one time only:

1. Copy the *Deploy Hook URL* from the service's Settings page on Render.
2. Add it as the repository secret `RENDER_DEPLOY_HOOK_URL` on GitHub
   (Settings → Secrets and variables → Actions).

Render sets `PORT=10000` for web services by default; the
Dockerfile `CMD` binds to `${PORT:-8000}`, so no port setting is needed.

Free web services spin down after 15 minutes without inbound traffic (the
cold start takes about a minute, so the first load after an idle period can
be slow). The service filesystem is also ephemeral: saved claim records
(SQLite) are lost when the service spins down or redeploys. The server does
not check Host headers by default (`FORMDESK_ALLOWED_HOSTS` unset), so
requests to the `*.onrender.com` host work without extra configuration. If
you set `FORMDESK_ALLOWED_HOSTS`, include the service hostname there.

Manual test results: automated tests cover tool wiring, annotations, bounded inputs,
progress, cancellation, run-once save, rules and the page tests (tool cards, approval
card, approval policy, full tool loop with a fake model session). Live checks on the
Render deployment (`https://ai-connect-sv1w.onrender.com/`):

- `/healthz` returns `{"status":"ok","commit":"<short commit>"}`, so you can see
  which commit is live (`"dev"` when run locally)
- The React page loads and shows "not connected" until an AI provider is linked

Still to verify live: connect with ChatGPT/Claude/Gemini, run `list_forms`,
run `extract_fields` over 60 seconds, stop-and-retry, close-tab-during-save,
and same questions on two providers.

## Next steps

- Run the remaining live checks listed above.
- Record a 2 minute video.
- MCP tasks.
- Visitor uploads.
- Move `PLAN.md` to `docs/plan.md`.

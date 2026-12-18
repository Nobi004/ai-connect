# Prompts to paste into OpenCode

Use Plan mode first (Tab), read the plan it gives, then switch to Build mode and say "go ahead".
Start a new session for each day. Commit when that day's tests pass.

## Start (paste once, in Plan mode)
Read AGENTS.md and PLAN.md. Then check the installed or current docs for the AI Connect README,
the guides "Your site's tools over MCP" and "Tool approval" (tensorpass.app/docs), and the MCP
Python SDK 2.x. Summarise for me: how progress keeps a long tool alive, how readOnlyHint affects
approval, and what the model is told after an interrupted call. Don't write code yet.

## Day 1
Build Day 1 of PLAN.md only. In server/: a uv project, scripts/make_forms.py that draws the 5
synthetic forms with Pillow, and the MCP server with all 5 tools (SQLite for records, cache for
extractions). extract_fields reports progress every 15 seconds and after each page and stops on
cancel. Mount MCP at /api/mcp in FastAPI, stateless, event-stream answers, with a simple rate limit.
Add the server tests from the test plan, using a fake slow OCR. Then show me how to run it and check
it with the MCP Inspector.

## Day 2
Build Day 2 of PLAN.md only. Create web/ with Vite, React 19 and TypeScript strict. Use
AiConnectProvider, ConnectButton and useAiChat with McpToolSource('/api/mcp', 'FormDesk'). Add
streaming answers, Stop, Try again, the answering account, own tool cards with a timer and a fields
table, and the system prompt from the plan. Proxy /api to the server in dev.

## Day 3
Build Day 3 of PLAN.md only. Add tool approval in ask mode with a rule on save_claim_record and my
own approval card that calls decide. Write the page tests from the test plan with Vitest and Testing
Library, including one full tool loop with runConversation and a fake session. Add a GitHub Actions
file running pytest, vitest, tsc --noEmit and lint.

## Day 4
Build Day 4 of PLAN.md only. Serve web/dist from FastAPI, add a /healthz route and one Dockerfile
with Python, Tesseract and the built page. Write the README with a mermaid diagram, run and test
commands, and next steps. Give me deploy notes for Render or Hugging Face Spaces. Don't deploy.

## After each day
Explain <file name> line by line, as if I have to defend it in an interview.

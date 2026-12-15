# sol_papers

Edexcel physics past papers, solved. The site pairs each frozen original
question paper (QP) with an official mark-scheme-worded solved paper and the
official mark scheme (MS), readable side by side in the browser with
annotation tools.

## Stack

- Next.js 16 + React 19 + TypeScript, Tailwind CSS v4, shadcn/ui
- bun as the package manager (`bun.lock` is authoritative)
- Prisma + SQLite (`db/custom.db`) for workspace state
- pdf.js for the reader; solved papers are generated PDFs with hand-positioned
  "ink" written by the scripts under `scripts/paper-pipeline/`

## Repository layout

```
src/app/                  Next.js routes (home page, workspace)
src/components/workspace/ Reader, annotation tools, library UI
src/components/ui/        shadcn/ui primitives
src/lib/                  paper registry (papers.ts), search, annotate engine
public/papers/            frozen solved papers (the product)
public/qp/                frozen original question papers
public/pdfjs/             pdf.js viewer assets
scripts/                  see scripts/README.md for the tooling layout
docs/SOLVED-PAPERS-PLAYBOOK.md  operating manual for producing solved papers
```

## Frozen artifacts — the one rule that matters

Everything under `public/papers/`, `public/qp/` and the three root manifests
(`papers.lock.json`, `qp.lock.json`, `ms.lock.json`) are **frozen**: finished
artifacts are never edited, renamed, regenerated or removed. Integrity is
proven byte-for-byte against the sha256 manifests by CI on every push and PR:

```
node scripts/verify-papers.mjs
node scripts/verify-qp.mjs
```

Reader PDF URLs are versioned with the manifest checksums so browser caches
can never serve a stale file.

## Deploying to Vercel

The site deploys as a standard Next.js app. The paper assistant (`Indigo`)
reads its AI credentials from the environment — without them every question
answers "The assistant is not configured on this deployment". Set these in
Project → Settings → Environment Variables:

| Variable | Meaning |
| --- | --- |
| `ZAI_BASE_URL` | OpenAI-compatible chat endpoint base (see providers below) |
| `ZAI_API_KEY` | API key for that endpoint |
| `ZAI_MODEL` | Model name (required by most gateways) |
| `ZAI_CONFIG` | Alternative to the pair above: a JSON object `{"baseUrl": "...", "apiKey": "..."}` |

The endpoint must speak the OpenAI chat-completions protocol
(`{baseUrl}/chat/completions`, Bearer auth, SSE streaming). Any provider
that does works — including genuinely free tiers:

| Provider | Free tier | `ZAI_BASE_URL` | `ZAI_MODEL` example |
| --- | --- | --- | --- |
| Google AI Studio (Gemini) | free, no credit card | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.0-flash` |
| Groq | free, no credit card | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` |
| OpenRouter | free `:free` models | `https://openrouter.ai/api/v1` | `meta-llama/llama-3.3-70b-instruct:free` |
| Cerebras | free daily allowance | `https://api.cerebras.ai/v1` | `llama-3.3-70b` |
| Z.ai open platform | paid per token | `https://api.z.ai/api/paas/v4` | `glm-4.6` |

Locally, the assistant also falls back to a `.z-ai-config` file, so none of
these variables are needed for `bun run dev` inside the usual sandbox.

Who the assistant is lives in `docs/agent/*.md` — IDENTITY, METHOD,
CONVERSATION, STYLE and GUARDRAILS. Edit those markdown files to change
how it teaches; no code change is needed.

## Development

```bash
bun install          # also runs postinstall: copies the pdf.js worker
bun run dev          # dev server on port 3000
bun run lint
bunx tsc --noEmit
bun run build        # standalone production build
bun test tests/annotate.test.ts   # annotation engine unit tests
```

## Producing a new solved paper

`docs/SOLVED-PAPERS-PLAYBOOK.md` is the step-by-step manual: survey the QP,
fetch the official MS, generate the ink (mark-scheme wording only), then pass
all seven verification gates before the paper joins the frozen archive.

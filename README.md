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

The site deploys as a standard Next.js app. The paper assistant
reads its AI credentials from the environment — without them every question
answers "The assistant is not configured on this deployment".

**Local development needs no credentials:** with no `ZAI_*` variables set,
the assistant falls back to the bundled `z-ai-web-dev-sdk` and its local
GLM model — the deployment keeps using whatever provider the environment
names (Groq on Vercel), so the two never interfere.

**Recommended provider: Groq.** Free, no credit card, fast streaming, and its
endpoint speaks the OpenAI protocol the assistant already uses:

1. Sign up at [console.groq.com](https://console.groq.com) (Google or email —
   no card required).
2. Open **API Keys** → **Create API Key**, copy it.
3. In Vercel, Project → Settings → Environment Variables, add:

| Variable | Value |
| --- | --- |
| `ZAI_BASE_URL` | `https://api.groq.com/openai/v1` |
| `ZAI_API_KEY` | your Groq key (`gsk_...`) |
| `ZAI_MODEL` | *(optional)* leave unset — Groq deployments pick the best available model automatically from the key's actual model list (`openai/gpt-oss-120b` preferred); set it only to pin a specific model |

4. Redeploy (Deployments → latest → **Redeploy**) so the new variables take
   effect.

**Health check:** after redeploying, open
`https://<your-deployment>.vercel.app/api/assistant` in a browser. It reports
whether credentials are present and which host/model they select (never the
key) — `{"assistant":{"configured":true,"host":"api.groq.com","model":"..."}}`
means the wiring is right. If a question still fails, the pane's error now
names the exact variable to fix (credentials, base URL or model).

Groq's free tier has per-minute and per-day request limits — plenty for one
student studying; if a burst hits them, the assistant's message says so and the
on-device fallback stays available.

Other OpenAI-compatible providers work the same way — set the pair and
optionally `ZAI_MODEL`:

| Provider | Free tier | `ZAI_BASE_URL` | `ZAI_MODEL` example |
| --- | --- | --- | --- |
| Google AI Studio (Gemini) | free, no credit card | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.0-flash` (default) |
| OpenRouter | free `:free` models | `https://openrouter.ai/api/v1` | `meta-llama/llama-3.3-70b-instruct:free` |
| Cerebras | free daily allowance | `https://api.cerebras.ai/v1` | `llama-3.3-70b` (default) |
| Z.ai open platform | paid per token | `https://api.z.ai/api/paas/v4` | `glm-4.6` |

`ZAI_CONFIG` is a single-variable alternative to the pair: a JSON object
`{"baseUrl": "...", "apiKey": "..."}`. Known free-tier hosts get a tested
default model even when `ZAI_MODEL` is unset.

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

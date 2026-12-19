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
docs/SOLVED-PAPERS-PLAYBOOK.md  operating manual and answer-writing rubric
docs/COWORKER-HANDOVER.md       who did what, branch state, decisions log
docs/agent/                     site assistant tutor prompts (not dev docs)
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

The site deploys as a standard Next.js app. The paper assistant reads its
AI credentials from the environment — without them every question answers
"The assistant is not configured on this deployment".

**Local development needs no credentials:** with no `ZAI_*` variables set,
the assistant falls back to the bundled `z-ai-web-dev-sdk` and its local
GLM model — the deployment keeps using whatever provider the environment
names (Groq on Vercel), so the two never interfere.

### The two models

The assistant's header carries a model selector. Both models receive
the same grounded context (agent docs, reference pack, open documents,
per-model teaching checklist) and are served by the same provider:

| Display name | Provider | Model ID |
| --- | --- | --- |
| Qwen 3.8 27B *(default)* | Groq | `qwen/qwen3.8-27b` |
| GPT-OSS 120B | Groq | `openai/gpt-oss-120b` |

Each model is tuned to teach the house method on its own terms — see
`src/lib/assistant/tuning.ts`: GPT-OSS rides a bounded reasoning effort
so its first token arrives in time, and every model gets an end-of-system
checklist naming the failure mode it drifts into (Qwen compresses the
working; GPT-OSS oversummarises) with those modes explicitly forbidden.

- The browser sends only the allowlisted slug (e.g. `qwen-3.8-27b`); the
  server validates it against the registry in
  `src/lib/assistant/models.ts` and injects the provider's real model id
  itself. An arbitrary model string from the browser is never trusted.
- A reader with no saved preference gets **Qwen 3.8 27B**. The chosen
  model is remembered in the pane's local preferences and restored on the
  next visit; an unknown or retired id falls back to the default.
- Changing models never touches the conversation history — it only shapes
  the next request.
- **No silent model switching.** If the selected model fails (quota,
  unavailability, downtime), the error names the model and the selector is
  the way to change it — the app never substitutes another model on its
  own.

**Recommended provider: Groq.** Free tier, no credit card, fast streaming,
and its endpoint speaks the OpenAI protocol the assistant already uses:

1. Sign up at [console.groq.com](https://console.groq.com) (Google or email —
   no card required).
2. Open **API Keys** → **Create API Key**, copy it.
3. In Vercel, Project → Settings → Environment Variables, add:

| Variable | Value |
| --- | --- |
| `ZAI_BASE_URL` | `https://api.groq.com/openai/v1` |
| `ZAI_API_KEY` | your Groq key (`gsk_...`) |

4. Redeploy (Deployments → latest → **Redeploy**) so the new variables take
   effect.

All credentials stay server-side; none of them ever reaches the browser.

**Health check:** after redeploying, open
`https://<your-deployment>.vercel.app/api/assistant` in a browser. It
reports which providers are configured and which host serves the default
model (never the key) —
`{"assistant":{"configured":true,"providers":{"groq":true},"host":"api.groq.com","model":"qwen/qwen3.8-27b","defaultModel":"qwen-3.8-27b","localFallback":false}}`
means the wiring is right. If a question still fails, the pane's error
names the exact variable to fix (or the model to switch away from).

Groq's free tier has per-minute and per-day request limits —
plenty for one student studying; when a burst hits them, the assistant's
message says so (naming the model) and the on-device fallback stays
available. No model is advertised as free or unlimited: quotas belong to
the provider account, not the app.

The `ZAI_*` pair is the Groq-side provider. `ZAI_CONFIG` is a
single-variable alternative: a JSON object `{"baseUrl": "...",
"apiKey": "..."}`. Locally, the assistant also falls back to a
`.z-ai-config` file, so none of these variables are needed for
`bun run dev` inside the usual sandbox. (`ZAI_MODEL` is no longer
consulted: models are chosen by readers, and the server allowlist is
the registry.)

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

Read `docs/COWORKER-HANDOVER.md` first for current state and branch map,
then `docs/SOLVED-PAPERS-PLAYBOOK.md`, the step-by-step manual and
answer-writing rubric: survey the QP, fetch the official MS and examiner
report, write answers fresh from the mark scheme (never copy an existing
solved paper), then pass all nine verification gates. Papers join the frozen
archive only on the owner's word; never push to `main` without asking.

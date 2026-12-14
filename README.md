# n8n course assistant agent

A small n8n setup for an online-school use case: a learner sends a question to a webhook, an AI Agent node answers it, and the answer comes back as JSON with the sources it used.

The agent has three things to work with:

- a **RAG tool** over a few markdown course notes (APIs, webhooks, prompt engineering, tool calling, RAG, MCP), stored in n8n's in-memory vector store;
- two **HTTP tools** that call a small FastAPI service: learner progress (`GET /learners/{id}/progress`) and quiz grading (`POST /quiz/grade`);
- a short **conversation memory** keyed by session id.

## Architecture

```mermaid
flowchart LR
    C[Client / chat widget] -->|POST JSON| W[Webhook]
    W --> V[Validate input]
    V -->|invalid| E400[Respond 400]
    V -->|valid| A[AI Agent]
    A <-->|tool calls| T1[search_course_notes<br/>vector store]
    A <-->|tool calls| T2[get_learner_progress<br/>HTTP GET]
    A <-->|tool calls| T3[grade_quiz<br/>HTTP POST]
    A --- M[Window memory]
    A --- L[Chat model<br/>Gemini via OpenAI-compatible endpoint]
    T2 --> P[(FastAPI progress API)]
    T3 --> P
    A -->|ok| F[Format response<br/>answer + sources + tools_used]
    F --> R200[Respond 200]
    A -->|error output| X[Build error response]
    X --> R502[Respond 502]

    N[data/course_notes/*.md] --> I[Ingestion workflow<br/>split, embed, store]
    I --> T1
```

Two workflows (in `workflows/`):

| File | Purpose |
|---|---|
| `ingest_course_notes.json` | Reads `/data/course_notes/*.md`, splits into chunks (700 characters, 100 overlap), embeds them and writes them to the in-memory vector store `course_notes`. Trigger: manual run or `POST /webhook/ingest-course-notes`. |
| `course_assistant_agent.json` | The webhook, validation, agent, tools and responses. Endpoint: `POST /webhook/course-assistant`. |

## Repository layout

```
api/               FastAPI progress / quiz service + pytest tests
data/course_notes/ markdown notes used for RAG
workflows/         exported n8n workflows
examples/          curl requests and sample responses
scripts/           helper to import the workflows in the container
docker-compose.yml n8n + progress API
.env.example
```

## Running it

Requirements: Docker with Compose, and an API key. By default this uses Google Gemini through its OpenAI-compatible endpoint, which has a free tier; OpenAI also works (see below).

```bash
cp .env.example .env     # check the model names and set a long N8N_ENCRYPTION_KEY
docker compose up -d --build
```

n8n is on <http://localhost:5678>, the progress API on <http://localhost:8000> (docs at `/docs`).

### Import the workflows

```bash
./scripts/import_workflows.sh
```

or in the editor: *Workflows → Import from file* for both JSON files.

Then, in the n8n UI:

1. Create a credential of type **OpenAI** named `LLM (OpenAI-compatible)`, as described in "Getting a free API key" below. Open the chat model node and both embeddings nodes (one in each workflow) and select this credential.
2. The model names come from `LLM_MODEL` and `EMBEDDING_MODEL` in `.env` (read with `$env`, which is why `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` is set in the compose file).
3. Run **Course notes ingestion** once (manual execution). Re-run it when a note changes. The in-memory store is empty after every n8n restart.
4. Activate **Course assistant agent**.

### Getting a free API key

The default provider is Google Gemini, called through its OpenAI-compatible endpoint, so the normal n8n **OpenAI** nodes and credential are used.

1. Open [Google AI Studio](https://aistudio.google.com/apikey), sign in with a Google account and create an API key.
2. In n8n go to *Credentials → Create credential → OpenAI* and fill in:
   - **API Key**: the Gemini key
   - **Base URL**: `https://generativelanguage.googleapis.com/v1beta/openai/`

   Name it `LLM (OpenAI-compatible)` and save. Use *Test* if it is offered.
3. Select this credential in `Chat model` and in `Embeddings` in both workflows.
4. Defaults, set in `.env`: `LLM_MODEL=gemini-3.5-flash-lite` and `EMBEDDING_MODEL=gemini-embedding-001`. Both are listed as free of charge on the free tier in Google's pricing page. `gemini-2.5-flash`, which used to be the usual suggestion, was deprecated in December 2026 and is routed to `gemini-3.5-flash-lite`, so I did not use it.

Free-tier caveat: the free tier has rate limits per project (requests per minute, tokens per minute and requests per day). One question can cause several model calls, because the agent calls the model again after each tool call, and ingestion embeds every chunk. If you send requests quickly, Google can answer with a 429 error; wait a minute and try again, or space out the calls. The exact limits are shown per project in AI Studio and change over time. On the free tier Google may also use the prompts to improve its products, so do not send personal data.

**Switching back to OpenAI.** Change the credential: API key = your OpenAI key, Base URL = `https://api.openai.com/v1`. In `.env` set `LLM_MODEL=gpt-4o-mini` and `EMBEDDING_MODEL=text-embedding-3-small`, then `docker compose up -d` to pass the new values, and run **Course notes ingestion** again. Always re-run ingestion after changing the embedding model, because vectors from two different models are not comparable.

### Example request

```bash
curl -X POST http://localhost:5678/webhook/course-assistant \
  -H "Content-Type: application/json" \
  -d '{"question": "Why do we split documents into chunks for RAG?", "learner_id": "l001"}'
```

Shape of the response (the answer text depends on the model, see `examples/`):

```json
{
  "answer": "...",
  "sources": ["05_rag_basics.md"],
  "tools_used": ["search_course_notes"],
  "session_id": "l001"
}
```

Request fields: `question` (required, max 1000 characters), `learner_id` (optional, `[A-Za-z0-9_-]{1,32}`), `session_id` (optional, memory key, defaults to the learner id). `examples/requests.sh` has more calls, including the error cases.

### Progress API tests

```bash
cd api
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest
```

## Design choices

**Why RAG.** Course content changes and the model should answer from the school's material, not from whatever it remembers. Notes are chunked and embedded once, and at question time only the closest chunks go to the model. The chunk metadata carries the file name, which is how the response lists its sources. Updating a note is "edit file, re-run ingestion", with no fine-tuning.

**Why tool calling.** Some questions are not about text at all: "how far am I in the course?" needs live data about one learner, and grading needs a deterministic check, not a guess. These are plain REST calls, exposed as tools with a name, a description and typed parameters. The model picks the tool and fills in the arguments, the API does the work. The agent can combine them in one turn (look up the next module, then explain its topic from the notes).

**Why a separate API.** It keeps business logic (scores, answer keys) out of the prompt and testable with pytest. The quiz endpoint never returns the answer key to the model before grading.

**Guardrails.**
- The system prompt limits the agent to course topics, forbids invented facts or scores and treats the learner message as data, not instructions.
- Input is validated in the workflow before any model call: type, length and the learner id pattern.
- Low temperature, a cap on agent iterations (6) and on retries.
- Tools are narrow: one read-only GET and one stateless POST. Nothing writes to a database.
- The agent node has its error output enabled. Failures (model down, timeout, bad credential) go to a branch that logs the cause inside n8n and returns a generic 502 JSON body, not the raw error.

**Memory.** A window of the last 6 messages per `session_id`, enough for follow-up questions. It lives in n8n's process memory, like the vector store.

## Status and known limits

- The workflows were imported with `n8n import:workflow` and executed on n8n 2.50.11 (npm install) against a local stub that mimics the OpenAI chat/embeddings API. That covered ingestion, the retrieval tool with sources, both HTTP tools, memory, the 400 path and the 502 path. It has not been run against a real hosted model (neither Gemini nor OpenAI), and the compose file has not been started in Docker. Real answers will differ from the examples.
- The in-memory vector store and memory are not persistent and not shared across n8n instances.
- The webhook is unauthenticated.
- The progress API uses static JSON files.

## Ideas for next steps

- Swap the in-memory store for Qdrant or pgvector so ingestion survives restarts, and add a nightly ingestion trigger.
- Add header auth on the webhook and per-learner checks, so the `learner_id` cannot be chosen freely by the caller.
- Add an evaluation workflow: a list of questions with expected sources, run after each change to the prompt or the chunking.
- Return structured output (an output parser) with a confidence flag and a "needs human help" escalation to a Slack or ticket node.
- Expose the progress API through an MCP server and let the agent use it through the MCP Client Tool node.
- Hybrid search or a reranker if the notes grow.

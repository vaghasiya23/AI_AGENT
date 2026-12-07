# Folio

An educational study agent built around source evidence. Upload course notes, inspect how retrieval ranks them, ask questions with page citations, and generate quizzes that record your progress.

Folio uses Gemini for tool calling, structured answers, visual transcription and evidence assessment. Embeddings and reranking run locally on CPU. The repository includes original sample course notes, an evaluation dataset and measured retrieval results.

![Folio retrieval comparison and source viewer](docs/workspace.png)

## Run locally

Python 3.13 is the tested version.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -c requirements-lock.txt
cp .env.example .env
# Set GEMINI_API_KEY in .env.
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://localhost:8000 and create an account. In **Source library**, choose **Load sample course notes**, or upload your own documents. The first indexed upload downloads approximately 90 MB of local model weights. Retrieval works without a Gemini key. The study agent and visual indexing require one.

If a local `.env` already exists, edit it directly. The configuration file is ignored by Git. Gemini model access and quota depend on the API project. Folio starts with `GEMINI_MODEL`. On overload or a rate limit it tries `GEMINI_FALLBACK_MODELS` in order (by default `gemini-3.1-flash-lite,gemini-3.5-flash`). Set that variable to an empty string to retry only the primary. The study session shows switches under **Inspect tool activity** and names the model that produced the answer or paper.

The sample library contains three original PDFs and fifteen pages. Try these questions.

- Compare bagging and boosting. Which learners can train independently?
- Why should preprocessing be fitted inside each cross-validation fold?
- Create a four-question quiz about decision tree pruning.
- What was Professor Mira Sen's exact salary in 2024? The supplied material cannot answer this.

## What is implemented

- PDF text, heading and table extraction with page renders. PPTX text, tables and embedded pictures. Markdown, text and image uploads.
- Optional Gemini visual indexing for diagrams and scanned pages. Generated visual transcriptions are labeled in the evidence viewer.
- BM25, normalized MiniLM embeddings with FAISS inner-product search, reciprocal rank fusion, and a TinyBERT cross-encoder reranker.
- A bounded Gemini tool loop with document search, source-page inspection, topic comparison and study-progress lookup.
- Structured factual claims with quoted evidence. Normalized quote matching, one citation-repair attempt, and a separate semantic verification request precede publication.
- Structured multiple-choice quizzes, server-side grading and persistent attempts.
- Source-based written exams with validated mark allocations, a student-only download, and a separate instructor source appendix.
- Account-isolated documents, cookie sessions, persistent conversations and explicit learning preferences.
- Request IDs for duplicate-run protection, persisted tool activity, model usage and latency.
- A responsive browser interface and FastAPI OpenAPI documentation at `/docs`.
- SQLite for local use and a Docker Compose configuration for MySQL.

## How a question becomes an answer

```mermaid
flowchart LR
  U[Question and recent conversation] --> A[Gemini tool loop]
  A --> S[Search documents]
  A --> P[Open source page]
  A --> C[Compare topics]
  A --> H[Read study progress]
  S --> E[Retrieved evidence]
  P --> E
  C --> E
  E --> G[Structured answer or quiz]
  G --> Q[Validate quotes and source IDs]
  Q --> V[Assess support for each claim]
  V --> R[Cited answer or abstention]
```

Search candidates always belong to the signed-in account. The model cannot choose another account or execute arbitrary Python, SQL or shell commands. Preferences are edited through explicit UI controls.

## Evaluation

Hybrid retrieval is the default based on the included ablation. Set `RETRIEVAL_MODE=rerank` to use the cross-encoder for agent searches.

Run the retrieval ablation with the actual local models.

```bash
python -m eval.retrieval
```

It reports passage-level Recall@K, MRR@K and nDCG@K at K = 1, 3, 5 and 10, plus per-query rankings and latency. The checked-in report includes corpus and question hashes.

Run live Gemini integration checks with an API key configured.

```bash
python -m eval.answers
```

These exercise cited answers, comparison, an unanswerable question, quiz grading and visual page inspection. They consume API quota. The fixture is small and authored for development. Results describe this fixture and need validation on independent course material before making broader quality claims.

See [the evaluation report](docs/evaluation.md), [the real-course pilot and review protocol](docs/course-evaluation.md), and [architecture notes](docs/architecture.md).

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

For browser checks, run `playwright install chromium`, start the server, then run `python tests/browser_smoke.py`. Screenshots are written under ignored `test-results/`.

The regression suite uses injected model doubles. It covers real API routes, account isolation, duplicate requests, PDF and PPTX parsing, image access, quote rejection, semantic rejection, tool budgets, grading, session revocation and cleanup after failed ingestion. Live model checks are run separately.

`requirements-lock.txt` captures the Python environment used for validation. Install it to reproduce the tested package versions.

## Docker and MySQL

Add `MYSQL_PASSWORD` and `MYSQL_ROOT_PASSWORD` to `.env`. Use URL-safe values for the application password because it is interpolated into the connection URL.

```bash
docker compose up --build -d
```

The app binds to localhost port 8000. MySQL stores metadata, users, vectors, conversations and progress. The application volume stores source files, page images and local model weights.

Use one application worker. The current background-run executor is in-process. Interrupted runs are marked failed during restart so they can be submitted again. A multi-worker deployment needs a shared job queue and leases.

For an internet deployment, terminate HTTPS at a reverse proxy, set `SECURE_COOKIES=true`, and set `ALLOW_REGISTRATION=false` after creating the intended accounts. Back up both database and application volumes.

## Current limits

- PDF reading order and table extraction use PyMuPDF heuristics. Complex layouts, formulas and merged table cells need manual inspection.
- PPTX diagrams built from grouped vector shapes retain extracted slide text. Embedded images receive visual transcription when enabled. Full-slide rendering is not implemented.
- Visual descriptions are model-generated evidence and can be wrong. Original images remain available for inspection.
- Exact quotations establish text presence. Semantic verification uses Gemini and can also make mistakes. An independent human-labeled faithfulness benchmark is still needed.
- FAISS indexes are cached in memory from vectors stored transactionally in the database. Each account's candidate corpus is loaded into memory. Large libraries need a different indexing strategy.
- Account registration has no email verification or password recovery. Public-service abuse controls and a distributed job system require additional deployment work.
- Database tables initialize automatically for this first schema. Future schema changes require migrations.

The earlier prototype's tracked environment files were removed from the index. Their historical commits still exist. Any credentials previously committed should be rotated before sharing the repository further.

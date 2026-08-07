# Self-Evaluating Lesson Content Generator

An agentic system that generates a beginner lesson on a given topic, judges
its own quality against a hard pass/fail rubric, and regenerates on failure
— without a human in the loop until the content is already good enough to
ship.

Built for the **GenAI Engineer – Content Systems** take-home assessment.
Submission topic: **Introduction to RAG (Retrieval-Augmented Generation)**.

---

## Architecture

```
                 ┌─────────────┐
   topic ──────▶ │  GENERATE   │◀────────────────┐
                 └──────┬──────┘                  │
                        │                          │
                        ▼                          │
                 ┌─────────────┐          FAIL (retry_count < MAX_RETRIES)
                 │  EVALUATE   │──────────────────┘
                 └──────┬──────┘
                        │
              PASS  or  retry_count >= MAX_RETRIES
                        │
                        ▼
                 ┌─────────────┐
                 │     END     │──▶ final lesson + rejection log
                 └─────────────┘
```

- **Generate node** — writes a standalone beginner lesson (or, on retry,
  revises the previous lesson using the evaluator's specific failure
  reasons — it never starts from scratch on a retry).
- **Evaluate node** — judges the lesson against 6 hard pass/fail
  checkpoints (no partial credit) and returns structured JSON.
- **Loop control** — max 2 retries, so the loop always terminates. If it
  still fails after 2 retries, the best attempt ships anyway and the log
  is flagged `SHIPPED_AFTER_MAX_RETRIES`.
- **Memory** — every genuine content failure (not API/system errors) is
  persisted to `memory/failure_patterns.json`, keyed by topic. On the next
  run of the same topic, those past failure reasons are injected into the
  generator prompt as "avoid these past mistakes" — this is the
  self-evolving part of the system.

Orchestration: **LangGraph** (`StateGraph`), model: **Azure OpenAI
(gpt-4o-mini)** via `langchain_openai.AzureChatOpenAI`.

---

## Why this design

- **Hard pass/fail, not a score** — a 1-10 rubric invites the model to
  rationalize a 6/10 as "good enough." Six independent boolean checkpoints
  force a real judgment on each dimension (accuracy, language level,
  examples, jargon, coverage, flow) with no averaging-away of a real
  problem.
- **Regenerate revises, not rewrites** — the retry prompt is given the
  previous lesson *and* the specific failure reasons, so it fixes what's
  broken instead of gambling on a fresh attempt.
- **System errors are never treated as content failures** — an Azure API
  timeout or a JSON parse error is not evidence the *lesson* is bad. Only
  genuine evaluator judgments get written to memory, so the self-evolving
  loop doesn't get polluted by infrastructure noise.
- **Bounded retries** — 2 retries max. If content genuinely can't be fixed
  in 3 attempts, the system ships its best attempt rather than looping
  forever, and flags this clearly rather than hiding it.

---

## Folder structure

```
genai-content-systems/
├── config/settings.py          # model, retries, temperature config
├── prompts/                    # generator / evaluator / regenerator prompt builders
├── graph/
│   ├── state.py                # LangGraph state schema
│   ├── nodes.py                # generate_node, evaluate_node
│   └── build_graph.py          # graph wiring + run_pipeline()
├── memory/
│   ├── memory_store.py         # read/write helpers
│   └── failure_patterns.json   # persists across runs
├── outputs/                    # final_lesson_*.md + rejection_log_*.json land here
├── tests/test_evaluator.py     # feeds a deliberately bad lesson, asserts it FAILs
└── main.py                     # CLI entry point
```

---

## Setup

```bash
git clone <this-repo-url>
cd genai-content-systems
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
cp .env.example .env           # then fill in your Azure OpenAI credentials
```

`.env` requires:
```
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini
AZURE_OPENAI_API_VERSION=2024-10-21
```

---

## Run

Normal run:
```bash
python main.py --topic "RAG (Retrieval-Augmented Generation)"
```

Demo mode — forces a deliberately bad first attempt so you can watch the
evaluator catch it and the regenerate loop fire (used for the assessment
video, never for a real submission):
```bash
python main.py --topic "RAG (Retrieval-Augmented Generation)" --force-fail-once
```

Run the evaluator unit test (feeds a hand-written bad lesson, asserts the
evaluator fails it on the right checkpoints):
```bash
python tests/test_evaluator.py
```

Outputs land in `outputs/`:
- `final_lesson_<topic>.md` — the passing lesson
- `rejection_log_<topic>.json` — every attempt, its full eval result, and
  what changed on retry

---

## Rubric

Each checkpoint is a hard PASS/FAIL — no partial credit:

| Checkpoint | What it checks |
|---|---|
| `ACCURATE_AND_GROUNDED` | No invented or misleading claims |
| `BEGINNER_FRIENDLY_LANGUAGE` | Short sentences, common words |
| `TEACHES_BY_EXAMPLE` | At least one concrete example, not just definitions |
| `NO_UNEXPLAINED_JARGON` | Every technical term defined at first use |
| `COVERS_KEY_POINTS` | What it is / why it matters / how it works, all present |
| `COHERENT_TEACHING_FLOW` | Logical order, no confusing jumps |

`overall_result` is PASS only if all six are PASS.

---

## Known limitations

- Memory matching is substring-based (`stored_topic in topic` or vice
  versa) rather than semantic — a future version could embed topic names
  for fuzzy matching across phrasings of the same concept.
- Only tracks failure *reasons*, not which specific attempts of previous
  runs generated them — for higher-volume use, per-checkpoint failure
  frequency counts would sharpen the injected hints further.
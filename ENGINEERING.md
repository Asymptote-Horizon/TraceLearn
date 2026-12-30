# Engineering guide

## Runtime and data

Next.js App Router mounts workspace.js after hydration. The normal frontend uses a development or Next server proxy. The Docker build exports static files instead and FastAPI mounts out/ after the API routes. app/api-client.js sends same-origin JSON under /api through next.config.mjs to FastAPI. FOLIO_API_URL overrides the local target at build time. Keep the backend on loopback. SQLite or PostgreSQL holds one versioned JSON workspace and a sessions table. The initial database loads backend/seed.json once. The FOLIO_DB variable selects a separate database file. Never commit databases, passphrases or session tokens.

A profile selection creates an eight-hour in-memory client bearer token backed by the active store. Signing out removes it. Refreshing the browser requires signing in again. Every write includes the current workspace version. The API uses a write transaction, checks permissions and rejects stale writes with 409. Refresh the queue and retry. Batch failures roll back all rows. Faculty see the class. The demo student sees records owned by Aarav Patil. Comparison results show peer IDs and offsets into the current document, without exposing peers’ raw text. The current snapshot recalculates matches against the latest local corpus. Export JSON at decision time if an evidence snapshot is needed.

This is a single-class demo. Student identity is a fixed profile, ownership uses a name, each profile passphrase is shared and the audit timeline is mutable by the database administrator. Use synthetic or authorised data only. Before a campus deployment add institutional login, immutable IDs, tenant and course boundaries, rate limits, retention controls, encrypted backups and a separate immutable evidence log. Large cohorts need an inverted index, background workers and a relational schema. Current pairwise analysis is quadratic in document count.

## Local methods

- PDF.js extracts text from digital PDFs up to 60 pages. A page with no text triggers local OCR. Mixed pages with some selectable text may miss text inside illustrations. English printed images require the Tesseract executable in PATH or TESSERACT_CMD. Handwriting is unreliable. Verify the transcript before deciding. DOCX reads body paragraphs and tables, without embedded images, headers or reliable reading order. Max 2 MB per browser file, 80,000 characters each and 20 submissions per batch.
- similarity.py matches five consecutive case-insensitive Unicode tokens. Each covered position counts once. The denominator includes permitted material. Peer-only coverage removes positions already covered by permitted sources. Inputs shorter than five tokens get no percentage.
- investigation.py retrieves the nearest document using sublinear TF-IDF and cosine similarity, requiring at least six distinct terms in the query and three shared terms. It ignores terms shorter than four characters. Word overlap is sensitive to topic and paraphrasing. This is lexical retrieval.
- Python analysis compares sets of four consecutive AST node kinds in breadth-first order with Jaccard similarity. It skips short or invalid trees and inputs beyond 30,000 characters. The 75% review cue is a heuristic. Shared templates can trigger matches and changing structure can conceal them. The parser never executes student code. Other languages support token matching only.
- Attach a CSV using exactly run,split,metric,percent. Use one unique tuple per line, no more than 200 data rows. The report requires one run and split per line and a metric expressed as a percentage. Example: Run A17 test accuracy: 94.2%. Supported splits are train, test, validation and dev. Metrics are accuracy, precision, recall and F1. The first 50 claims are checked with exact decimal subtraction. Missing or ambiguous keys are unverified. The log is self-reported. Draft changes are separate, limited to selected numeric units.
- AI declarations use a faculty-selected rule stored at upload time. Writing variation is sentence-length population standard deviation divided by the mean, for at least five sentences. No validated AI-authorship or rewriting detector is present. humanizer.py adds a separate text-manipulation indicator: hidden format characters and mixed Latin/Cyrillic/Greek words, a short list of tortured phrases, and glossary drift (course terms replaced by word-level synonyms, from backend/humanizer_terms.json). It is deterministic and offline, returns no probability and caps its level at medium (one indicator type low, two or more medium). Texts under 20 words skip the word-level checks and report insufficient. Code submissions (`code=True`) also skip tortured-phrase and glossary-drift checks so identifiers and comments do not create noise; only hidden-character and lookalike-letter checks run on code. Output includes `types_found` and `types_checked` counts (never a probability or percentage), and `pipeline.py` adds the neutral review cue `"Text manipulation cues"` to `reasons` when `level` is `low` or `medium` without changing submission status. Offline raw-count evaluation uses `tests/humanizer_holdout/` and `python tests/run_humanizer_holdout.py`. Better paraphrasing tools leave fewer traces, so no indicators never shows human authorship. The seed lists were written by the team, not measured against real tool output. Sentence style and syntax matches cannot determine intent.
- The local viva prioritises contradictory results, function names and selected course concepts. Follow-ups quote part of the last answer. A faculty member can edit the question and record three rubric judgements. There is no automated grade.

## API map

See /docs on port 8000 for request schemas. Protected endpoints use Authorization: Bearer followed by the token.

| Endpoint under /api | Input and result |
| --- | --- |
| GET health | SQLite readiness |
| POST / DELETE session | role and optional passphrase, snapshot and token / sign out |
| GET workspace | Current role-filtered snapshot |
| POST submissions or references | Version and items, updated snapshot and created IDs |
| POST policy | Faculty changes the rule for future submissions |
| POST extract | Base64 image or DOCX to plain text |
| POST submissions/{id}/suggest | Faculty-approved context and version to editable question |
| POST submissions/{id}/events | Action, reason and optional rubric to updated state |
| GET validation | Faculty-only synthetic checks |
| GET moodle | Faculty-only assignment names and IDs |

## Optional integrations

Provide environment variables to the Python process only. For independent startup, set them in the backend terminal before uvicorn. Use --env-file .env with uvicorn. The optional .cmd launcher uses .env when present.

- OPENROUTER_API_KEY enables explicit faculty requests to https://openrouter.ai/api/v1/chat/completions with model openrouter/free. Only the displayed editable context and fixed system prompt are sent. Model selection varies. Check the text for personal data before sending. Requests time out after 12 seconds of network inactivity. Missing key, rate limits and invalid responses fall back to a local draft. A model question is never sent directly to a student. See https://openrouter.ai/docs/cookbook/get-started/free-models-router-playground.
- MOODLE_URL must be a trusted HTTPS site root, MOODLE_TOKEN an approved service token and MOODLE_COURSE_ID a numeric course. Enable mod_assign_get_assignments. The Course policy page only reads assignment names and IDs. No submissions or outcomes sync. See https://moodledev.io/docs/5.1/apis/subsystems/external.
- TRACELEARN_FACULTY_PASSWORD sets an optional passphrase for the demo faculty role. Leave unset for a controlled local rehearsal. Both role passwords are required in the Docker deployment. Restrict access to trusted testers.

## Test scope

The 20 software checks cover text, Python, reported results, declarations and draft changes. They do not validate handwriting, OCR accuracy, human authorship or real-world precision and recall. For a fuller evaluation, collect authorised labelled samples by course and language, separate templates and train/test sources, have two faculty independently adjudicate conflicts, and record per-category false positives, recall, trace coverage and latency.

Optional browser test: install Python Playwright and Chromium, build Next, ensure ports 8000 and 3067 are free, then run python tests/live.py from the root. It uses disposable SQLite data. Screenshots are stored in logs. The original legacy HTML demo is separate from this release.



## V2 implementation decisions

- One interface, two serving modes. Local changes use the Next.js dev server. The hosted screen has no server-rendered data dependencies, so a static export and one FastAPI process avoid a second service and cross-origin tokens. Revisit this if adding Next server actions.
- storage.py chooses FOLIO_DB first for disposable test data, then DATABASE_URL for PostgreSQL, otherwise local SQLite. Hosted mode rejects SQLite. The PostgreSQL adapter uses a transaction-scoped advisory lock and the tracelearn schema. It creates tables on demand and stores session expiry as double precision. Parameter substitution is only for fixed internal statements. Do not accept SQL from clients.
- This keeps V1's snapshot format and serialises all workspace access, including reads. It makes stale writes easy to reject. It also holds a lock during analysis. Replace with separate tables and saved analysis versions before increasing cohort size. No SQLite-to-Neon copy happens automatically.
- Each report claim is keyed by one run, split and metric. When two values differ, the other-split search requires the same metric, same run and exact reported decimal. Up to five alternatives are shown. A matching value suggests a question. It cannot establish a copying event. CSV rows count logical records including the header. Use simple one-line records with no blank lines.
- Direct comparison describes evidence availability. It is not a probability. Similar structures and writing style are weaker clues. No estimate of guilt is computed.
- /api/live only checks process availability. /api/health also opens the store and can initialise seed data. check_neon.py is read-only.

## Test commands

Run from the repository root after the README installs. Use sample data only. No real keys are needed.

```powershell
python -m unittest tests.test_review tests.test_v2
node --test tests/*.mjs
python -m backend.validation
npm run build
python tests/http_flow.py
npm run export
python -m pip install playwright
$env:TEST_BROWSER='msedge'
$env:TEST_STATIC='1'
python tests/live.py
```

Use installed Edge for the last command or omit TEST_BROWSER and install Playwright Chromium. Stop anything using ports 8000 and 3067 first. Run npm run build again before using next start after an export. The browser test checks the exported UI with temporary SQLite when TEST_STATIC is set. It does not exercise Docker itself. VALIDATION.json is a synthetic run, with machine-specific timings.

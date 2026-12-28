# TraceLearn V2

Working demo for TechFiesta EE-03, GenAI-Resilient Engineering Assessment. Review a submission, find the source of a result, ask a question and record the student's reply or appeal. Use synthetic data only. The two profiles are shared.

## Run locally

Use Python 3.13 and Node.js 22. In the project folder, open two terminals.

**API**

```powershell
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --reload-dir backend --env-file .env
```

If you have no .env, omit --env-file .env. Use .env.example as a template. DATABASE_URL selects PostgreSQL. Leave it blank for SQLite. FOLIO_DB overrides it for isolated rehearsals. OPENROUTER_API_KEY is optional. Never commit .env.

**Interface**

```powershell
npm ci
npm run dev
```

Open http://localhost:3000. On later runs skip both install lines. If PowerShell blocks npm, use npm.cmd. No virtual environment required for these commands.

## Read next

- [Current features and limits](docs/CURRENT.md)
- [Three-minute walkthrough](DEMO.md)
- [Render and Neon](docs/RENDER.md)
- [Code, tests and API](ENGINEERING.md)
- [Development rules](AGENTS.md)

The optional Windows double-click launcher still creates its own virtual environment. Use the commands above if you prefer your installed Python.

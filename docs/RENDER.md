# One Render service and one Neon database

1. Open the GitHub repository. Confirm Dockerfile, package.json and backend are at the root of main. If you put the app in a subfolder instead, set Render's Root Directory to that folder.
2. In Neon, use a dedicated demo database. Copy the pooled connection string from Connect with its SSL settings intact. The database role needs permission to create the tracelearn schema. Existing SQLite data is not imported.
3. In Render choose New → Web Service, connect the repository, select main, Docker and the free instance if offered. Keep the Dockerfile at ./Dockerfile and leave the Docker command override blank. The image builds Next.js once. FastAPI serves both the UI and /api on Render's PORT.
4. In Environment enter these values individually, without enclosing quotes. Never upload .env to GitHub.

| Name | Value |
|---|---|
| DATABASE_URL | Pooled Neon URL |
| TRACELEARN_FACULTY_PASSWORD | A long random passphrase shared only with reviewers |
| TRACELEARN_STUDENT_PASSWORD | A different long random passphrase for the demo student |
| OPENROUTER_API_KEY | Optional, only if asking for cloud questions |

Docker sets TRACELEARN_HOSTED=1. Leave FOLIO_DB unset. DATABASE_URL_UNPOOLED is unused. Avoid leading or trailing spaces. Do not prefix secrets with NEXT_PUBLIC_.

5. Set the health check path to /api/live. Deploy. This checks the web process only. Visit /api/health once to initialise the tables and check that database says postgres. Sign in with each profile. Import examples/report.txt with examples/results.csv, then sign out, sign in and confirm that the new record is still there after a redeploy.
6. Send the link to the team. Share the relevant passphrase privately. The shared student can see all of Aarav's records. Never use real submissions or leave this demo exposed to an uncontrolled audience.

## If something breaks

- A sleeping free service can take time to start. Open it before presenting. The local filesystem is temporary.
- /api/live works but /api/health fails → check DATABASE_URL, role permissions, both distinct passwords and whether FOLIO_DB was set. Check server logs privately. Do not share raw logs containing connection details.
- Local Neon check → run python check_neon.py from the project root. It only reads. A blocked TCP port 5432 does not establish that the password is wrong.
- Wrong demo data → confirm the Neon branch and database. Use a fresh branch or separate database for rehearsal. Keep the original data.
- Rate limit or missing OpenRouter key → use the local question. Never paste real student data into the excerpt.

[Render Docker](https://render.com/docs/docker) · [Free instance limits](https://render.com/docs/free) · [Neon connection guide](https://neon.com/docs/connect/connect-from-any-app)

# Humanizer holdout set (offline evaluation)

This folder is an offline evaluation harness for `backend/humanizer.py`. It is **not** used by the web UI or API.

## Layout

- `human/`: plain synthetic texts written by teammates.
- `tool/`: the same synthetic texts after being run through real paraphrasing or humanizer tools (to be filled in by teammates later).
- `manifest.csv`: records every file with columns `file,kind,tool,date`.

The three files currently in each folder are **synthetic placeholders only**, with fully invented content, so the runner can be tested end to end before real tool outputs are collected.

## Rules

1. Use **invented text only**. Never add real coursework, graded submissions, or student data.
2. Check each external tool's terms of service before pasting text into it.
3. Record the tool name and run date for every file in `manifest.csv` using the columns:

   ```csv
   file,kind,tool,date
   ```

4. Report **raw counts only** (texts tested, flagged in `human/`, flagged in `tool/`, missed in `tool/`, and insufficient). Do not convert counts into percentages, probabilities, or misconduct claims.

## Run

```powershell
python tests/run_humanizer_holdout.py
```

# Text manipulation indicators (humanizer detection)

Part of TraceLearn V2, built for EE-03 (GenAI-Resilient Engineering Assessment).

## What it does

Some students run text or code through a paraphrasing or "humanizer" tool to hide that it was machine-written or copied. Those tools sometimes leave small, visible traces. This feature looks for those traces in a submission and shows them to the reviewer with the evidence. It is a cue for a conversation, not a verdict.

It does **not** say whether a student or an AI wrote the work. It gives **no percentage and no "AI score"**.

## The three checks

| Check | What it looks for | Example | Runs on |
|---|---|---|---|
| Hidden or lookalike characters | Invisible format characters (such as a zero-width space) and words that mix Latin letters with Cyrillic or Greek lookalikes | `desc​ent` with a hidden character, or a Latin word containing a Cyrillic "а" | Prose and code |
| Tortured phrases | Odd replacements for standard technical terms | "counterfeit consciousness" for "artificial intelligence" | Prose only |
| Glossary drift | A course term whose words were swapped for synonyms | "slope plunge" or "incline decline" for "gradient descent" | Prose only |

For code, only the first check runs. Word checks are noisy on identifiers and comments.

## What the reviewer sees

In the Evidence tab, inside "AI & writing signals", a block called **Text manipulation indicators** shows:

- a level: `none`, `low`, `medium` or `insufficient text`
- how many check types found something, for example "2 of 3 checked"
- the indicators and up to five findings with their detail
- the limitations and an innocent-explanation line

How the level is set:

| Level | Meaning |
|---|---|
| none | Nothing found |
| low | One kind of check found something |
| medium | Two or more different kinds found something. This is the highest level. |
| insufficient text | Under 20 words and nothing found, or empty code. Word checks were skipped. |

A `low` or `medium` result adds the neutral review cue **"Text manipulation cues"**, so the submission appears under the existing "Any review cue" filter. It never changes a status, a decision or an appeal.

## What it is based on

- **Task requirement.** The EE-03 statement asks for explainable findings and traceable evidence, and says the system must not declare a student guilty from a detector score alone. This is why the output is a list of evidence with a level capped at medium, and why no probability is shown. DECISIONS.md says percentages should wait until they are calibrated on unseen examples.
- **Tortured phrases.** Researchers studying scientific papers produced by paraphrasing tools have described "tortured phrases", where a standard term is replaced by an odd synonym (the work is commonly credited to Cabanac, Labbé and Magazinov, 2021). The phrase list here is our own short seed list, not their data set. Check the original sources before citing them.
- **Hidden and lookalike characters.** Unicode defines "format" characters (category Cf) that do not show on screen, and publishes guidance on confusable characters that look alike across scripts (Unicode Technical Standard #39). We use Python's `unicodedata` module to find them.
- **Glossary drift.** A course term can be replaced word by word. We compare windows of the text with a glossary and a small synonym table.
- **Existing design.** The code fills the team's reserved `backend/humanizer.py` slot and the `rewrite` field that `pipeline.py` already stored, so no new data path was added.

The phrase, glossary and synonym lists in `backend/humanizer_terms.json` were written by the team (one by Claude) as a synthetic seed. They are not measured against real tool output.

## Limits and honest warnings

- **No indicators does not mean human-written.** Better humanizers and AI-written code often leave no traces. This check will miss them.
- **False alarms are possible.** Pasted text, templates, translation tools and non-native English writing can trigger word-level cues. Reviewers must ask the student before drawing any conclusion.
- **Not an authorship detector.** It cannot show who wrote something or whether a student meant to deceive.
- **The word lists are small.** Glossary drift catches only the synonyms in the table.
- **Offline mode.** The browser-only fallback shows "Not available in offline mode".
- **Student draft.** The `prior_draft` input is accepted but not yet used by any check.

The stronger evidence for "the student did not do the work" is still the Understanding tab: a reviewer asks the student to explain their own work.

## Where the code is

| File | Role |
|---|---|
| `backend/humanizer.py` | The checks and the level |
| `backend/humanizer_terms.json` | Phrase, glossary and synonym lists (edit here to extend) |
| `backend/pipeline.py` | Calls the check, passes `code=True` for code, adds the review cue |
| `workspace.js` (`rewritePanel`), `public/studio.css` | The panel in the Evidence tab |
| `tests/test_humanizer.py` | Unit tests: trigger, innocent control and too-short input for each check |
| `tests/humanizer_holdout/`, `tests/run_humanizer_holdout.py` | Harness for measuring misses and false alarms with real tool output |

## How to test it

```powershell
python -m unittest tests.test_humanizer tests.test_review tests.test_v2
node --test tests/*.mjs
python -m backend.validation
npm run build
```

Then run the app (see the main README), submit a text that contains a hidden character and a phrase such as "counterfeit consciousness", and open its Evidence tab. A clean text should show `none`.

To measure real accuracy, put invented texts in `tests/humanizer_holdout/human/`, put the same texts after a paraphrasing tool in `tool/`, fill in `manifest.csv`, and run `python tests/run_humanizer_holdout.py`. It prints raw counts only (false alarms, caught, missed, insufficient). Use invented text only, never real coursework, and check each tool's terms first. The six files currently in those folders are placeholders written by hand, not real tool output, so their counts mean nothing.

## Not tested yet

- The panel in a real browser, print view and JSON export (checked only through the API and a script).
- Real humanizer tool output (the holdout harness exists, the data does not).
- Different languages and long documents.

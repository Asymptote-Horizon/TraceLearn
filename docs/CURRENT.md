# What a teammate can try today

Use the sample class. The first time you open a fresh database you get nine submissions. Changes are shared. If someone else edits a case, reopen the queue before saving.

## One review from both sides

1. Choose Faculty. Search #7 or filter Result mismatch. Open the image classifier report. The large queue suggestion always looks at all pending submissions, even while you filter the list.
2. Open How was this checked? The report labels 94.2% as test accuracy. The CSV gives 82.7% for test and 94.2% for validation. Check the run, metric, line and row before drawing a conclusion. A typo or a different run is possible.
3. Under Understanding, edit and send a question. Switch to Student and open #7. Explain the difference. The same record returns to Pending.
4. As Faculty, read the response. Accept or request a revision with a reason. The optional rubric covers reasoning, implementation and transfer. After a revision request the student can appeal. Faculty can accept or request revision again. There is no separate appeal officer or linked resubmission yet.
5. Export JSON before changing the reference library. New submissions and references can change results when the workspace is recalculated. Print from Evidence for a visual copy.

## What EE-03 asks for

| Area | V2 behaviour | What remains open |
|---|---|---|
| Text | Highlights exact runs of five tokens and shows vocabulary similarity | Paraphrases can evade it. No internet search or trained AI detector |
| Code | Python syntax patterns and token overlap | No execution, no multi-language structural engine or line-by-line structural trace |
| Reports | Extracts text and checks selected percentages against CSV | No chart reading, no independent reproduction of experiments |
| Provenance | Compares pasted draft and permitted references | Cannot prove authorship, file dates or commit history |
| Inconsistencies | Matches run, split and metric. Suggests up to five other splits with the same value when a matched row disagrees | Needs a structured log. No fuzzy association of unknown runs |
| Policy | Compares declarations with the rule saved at upload | Cannot verify whether a declaration is true |
| Confidence | Direct comparisons, indirect clues and missing evidence are explained separately | No calibrated probabilities or reliable AI attribution |
| Review | Questions, written response, rubric, decisions and appeal history | Shared identities. No independent audit guarantee |
| Batch and dashboard | Faculty can submit up to 20 items per batch. Search by title, owner or ID and filter by status or evidence | One class. No background processing or large-cohort performance guarantee |
| Integration | Optional OpenRouter question draft and Moodle assignment list | No automatic Moodle import or grade write-back |

## Failure cases to show instead of hiding

- A four-token answer cannot form a five-token match. A missing percentage is different from zero overlap.
- A permitted template may explain a high match. Check the peer-only count before asking about shared work.
- A log without a matching split gives an unverified result. Duplicate keys are refused. A fabricated but internally consistent log can pass.
- Renaming variables can preserve the Python structure. Unrelated textbook implementations can look similar.
- OCR can change a decimal point. Verify the transcript against the original. Page locations in this demo refer to extracted text, not original PDF coordinates.
- Submit examples/corrected.txt with the same CSV. It should agree even if the wording still overlaps. That distinction is the point of the exercise.

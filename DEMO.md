# A three-minute demonstration

## Before judging

Use README.md to start locally. For a clean offline rehearsal, run the backend without --env-file and set $env:FOLIO_DB="$PWD/rehearsal.sqlite3" first. Use a different unused filename for judging. Clear FOLIO_DB before returning to Neon. Start the frontend separately. On a hosted instance, agree who will change the sample records before rehearsal.

## 0:00–0:45 · The result that changed

Open Faculty and select Inspect evidence for case 7, Image classifier. The report claims 94.2% test accuracy for A17. Expand How was this checked? Row 2 says validation 94.2%, while row 3 says test 82.7%. The gap is 11.5 percentage points. The number exists, but the split differs. We need the student's explanation.

To reproduce from scratch, open Bulk import, name the student Aarav Patil, choose examples/report.txt, open Attach experiment results, choose examples/results.csv and submit. To demonstrate a negative control use examples/corrected.txt. Reusing the two reports also creates expected text overlap. The matching run result should now agree.

## 0:45–1:40 · Assess understanding

Open Understanding. Use the local question or review the editable excerpt and explicitly request an OpenRouter draft. Check the proposed wording before sending. Switch to Student, open the same case and answer in Understanding.

Suggested rehearsal response: “I copied the validation result into the test row. I would need the prediction counts to verify the percentage independently. I would relabel the first figure and report 82.7% for test accuracy.”

Return as faculty. A follow-up uses the latest response. Under Review history, select Revision requested, fill the optional rubric and record a reason. The student can appeal with a clarification. Faculty resolve it in Appeals. Case 3 starts with a pending appeal if time is short.

## 1:40–2:25 · Two kinds of similarity

Case 1 contains 23 matching tokens out of 78 in permitted notes. Select the source to highlight the passages. The 29% figure measures wording overlap. Ask why BFS can minimise hops yet fail to minimise time. Cases 8 and 9 rename Python identifiers but keep the same structure. Compare structural overlap against literal matches. Similar structure can occur independently in standard exercises.

## 2:25–3:00 · Demonstrate accountability

Show Validation, rerun the cases and open a decision history. Use JSON for a machine-readable report or Print / PDF on Evidence for a printed record. Explain that the test suite measures software behaviour. It cannot support a claim about detector accuracy.

## Likely judge questions

- How do you avoid punishing permitted help? Show the source breakdown and the saved course rule, then show the response and appeal path.
- Can you prove the log is genuine? No. It is supplied evidence. Independent verification would need an authenticated experiment store.
- What if the model is unavailable? Matching, discrepancy checks, local viva prompts and review continue without external APIs.
- What if a student copies an AI-generated answer into the viva? Ask for a live change, alternative input or counterexample. This prototype supports faculty judgement and does not proctor the student.


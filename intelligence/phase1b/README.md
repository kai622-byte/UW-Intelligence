# UW Intelligence · Admitted retail submission review

[Open the offline pilot](Submission-Review.html) · [Phase 1 criteria](../phase1/README.md) · [Placement research](../../docs/plans/2026-12-14-0017-phase-1b-placement-intelligence-plan.md)

The pilot asks whether another underwriter can pick up a submission, tell what has been checked and identify the next useful question. Use a fictional or de-identified account. All records and conclusions are entered by the reviewer. The application runs in a browser with no account, server or model calls. External references open only on request.

## Walk through the hotel file

1. **Placement.** The retail agent says the incumbent is leaving. The renewal position is unknown. Record the original source and distinguish a reported reason from a supported fact. Editing this narrative leaves the technical checks unchanged.
2. **Evidence.** Open H014. The invoice only covers the west wing. Choose **Try a sample reply from engineering** and inspect the fictional survey. Confirm its scope before adding the record. The queue now invites a comparison. Record the judgment that the west wing was replaced in 2026 and the east wing retains a 2012 membrane. A later correction reopens the item.
3. **Look across lines.** H084 has conflicting accounts of one airport trip. H046 has a payroll record with an uncertain location. H023 has no review yet. H001 has an explained match. The five selected checks illustrate different states and leave the rest of the library outside the queue.
4. **Handoff.** Prioritize one question, record who should answer and edit the overall next action. Print or download a text brief with sources, open work and conclusions. Save the review separately for later editing.

## Start a file

Choose one operation, an effective date and one or more requested lines. The pilot uses the [Phase 1 library](../phase1/knowledge.json) for all seven specialties and five lines. It starts with the field guide's suggested checks and the common account questions. **Add check** searches other applicable criteria. An item outside the queue carries no conclusion. Mark a queued item inapplicable only with a reason and no active evidence.

Revenue below $10 million is small, $10 million through $1 billion is middle market and above $1 billion is large. Blank revenue stays unclassified. More than 100 locations applies large review depth to all lines. Large casualty affects only requested casualty lines. Scope stays fixed within a file. Start a separate review if the requested scope changes.

**Save file** downloads a plain JSON snapshot including earlier evidence, exclusions and item reviews. **Open file** restores a snapshot for this edition and checks the scope and history. The format is local to this pilot. The placement narrative and overall next action retain only their latest edits. There is no autosave, encryption, authentication or tamper protection. Protect downloaded files and use only approved de-identified examples. The file limit is 10 MB.

## Evidence and handoff boundaries

The reviewer checks original record identity, scope and independence. Use the same identifier for extracts from one record. Matching identifiers ignore case and repeated spaces. Two scoped records with distinct identifiers enable a human comparison. Different identifiers cannot establish independence on their own. A discrepancy remains open until resolved. Changes to previously compared records require review again.

Stable Phase 1 IDs and line codes connect each entry to its investigation method. The [Workbench assessment](../Workbench-review.md) describes the proposed integration. The pilot has no access to Workbench submissions, source verification, rating or authority. No quote, appetite score, binding action or external communication is generated.

## Rebuild and test

From the repository root run the following commands.

```sh
python3 intelligence/phase1b/build.py
node intelligence/phase1b/tests/scope.cjs
node intelligence/phase1b/tests/review.cjs
```

The builder embeds the catalog, markup, CSS and JavaScript in one file. The optional development test `node intelligence/phase1b/tests/offline.cjs` requires Playwright with Chromium. Set `BROWSER_PATH` to select a local Chromium executable. It uses offline browser contexts at desktop and mobile widths. The tests exercise synthetic workflow behavior. They do not measure underwriting accuracy or commercial outcomes.

# Night Audit

Open [index.html](index.html) directly in a modern browser with JavaScript enabled. Keep the game folder together. All artwork, exercises, definitions and coaching are local. No server, account or install is needed.

## Playing a file

1. Choose any gold marker at the hotel. Read the records for free, then use **Cite for** to pin one record for Property and one for Casualty. Citations can change before filing.
2. Open the phone counter to compare possible calls. The first two fit the deadline. A call includes an interview and a document. Repeated information earns less credit. Overtime costs up to four points per additional call.
3. Review the terms in both disciplines. The worksheet accepts dollars for Harborlight, claims per 10,000 occupied nights for Northline and millions of dollars for Meridian. Check your figures to unlock unscored sliders. Dotted terms and the guide offer help.
4. Review the assembled note and file it. Inspect the incident, score and reasoning for each choice. **Revise terms** keeps your evidence and calculation. **Restart** lets you change the investigation. The case selector above the property name returns to any unlocked file.

Use Tab and Enter or Space to operate controls, arrow keys for sliders and Escape to back out of a dialog. Progress saves locally when the browser permits storage for local files. A private session or a different file path can start a new save. Restarting the entire game also clears the personal bests.

## How coaching works

Scores are out of 100. Five exhibit files earn 10 points and two relevant citations earn up to 12. Two targeted calls can earn 8. Correct arithmetic earns 20 on the first attempt, 16 on a retry or 8 for using the worked example. Two Property decisions earn up to 18 and four Casualty decisions earn up to 32. An unread supporting exhibit limits judgment credit. Assuming a specific unverified interview finding can lose the decision's credit.

The incidents are fixed stress tests. The consequences and coaching respond to the selected terms and evidence. The cases follow a fictional acquisition sequence. The next buyer's facts do not change based on an earlier score. The game uses structured decisions and simplified policy excerpts. It does not calculate real premiums, determine coverage or grant authority.

## Maintenance and verification

- [cases.js](cases.js) defines the fictional file contents, coordinates, options and decision references. [engine.js](engine.js) implements the math and scoring. [app.js](app.js) handles navigation, interaction and local saves.
- [guide.js](guide.js) is generated from the shared [training index](../curriculum/underwriting.json). The guide displays case-relevant entries for the current tier. Run `python3 game/extract_guide.py` from the project root after curriculum changes.
- [Art prompts](art/prompts.md) record the built-in image generation prompts for [Harborlight](art/harborlight.webp), [Northline](art/northline.webp), [Meridian](art/meridian.webp), [portraits](art/people.webp) and [evidence](art/exhibits.webp). Pictures are illustrative. Use the dated records to establish facts.
- Run `node game/tests/logic.cjs` from the project root for formula, workbook parity and scoring checks.
- The optional `node game/tests/offline.cjs` browser test uses a development copy of Playwright and Chromium. Set `BROWSER_PATH` for a local Chromium binary. Set `SHOTS` to an existing folder for inspection screenshots. The browser runs offline against the file URL.

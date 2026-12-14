<img src="assets/icon.svg" width="64" height="64" alt="">

# Underwriting Intelligence Lab

This project extends the hotel underwriting research to seven U.S. commercial specialties. It holds the underwriting evidence library, a proposed integration with UW Workbench and the original training cases.

**Getting started on GitHub** — Use **Code → Download ZIP** and extract it, or clone the repository. Open the [specialty guide](intelligence/phase1/Specialty-Guide.html) or [Night Audit](academy/Night-Audit.html) locally in a browser. Both run offline without a server. External reference links require an internet connection.

The guide is a research edition for human review. Phase 1B interviews and file validation are planned. The Workbench skills are a draft for evaluation.

## Underwriting intelligence

- [Phase 1B research plan — Why did this submission reach us?](docs/plans/2026-12-14-0017-phase-1b-placement-intelligence-plan.md) compares retail admitted and wholesale E&S placements and proposes a four-week pilot to test which information improves underwriting decisions.
- [Open the Phase 1 field guide](intelligence/phase1/Specialty-Guide.html) for all seven specialties. Choose operations, account size and lines, then review the evidence, interview examples and triggers for follow-up.
- [Use the Phase 1 Excel workbook](intelligence/phase1/outputs/phase1/Specialty-Underwriting.xlsx) for the six new specialties and [the hotel workbook](research/Hotel-Underwriting-Guide-WC-and-Auto.xlsx) for hospitality.
- [Read the review method](intelligence/phase1/README.md) and [inspect the Phase 1 data](intelligence/phase1/knowledge.json). This research edition is separate from the draft agent package below.

### Original prototype and Workbench assessment

- [Explore the evidence library](intelligence/Underwriting-Intelligence.html) by operation, account size and coverage line. Select several operations, add large casualty or portfolio review and export the current questions.
- [Read the UW Workbench assessment](intelligence/Workbench-review.md) for the agent architecture, reproduced completion gap, proposed changes and pilot files.
- [Trace all 137 hotel decisions](intelligence/hotel-crosswalk.md) to their investigation methods, specialist review or other treatment.
- [Review the structured catalog](intelligence/catalog.json) and [draft skill version](intelligence/Workbench-skills-DRAFT.zip). The ZIP is based on the GitHub seed. Compare against the active organization version before any pilot.

## Training and hospitality research

- [Play Night Audit](academy/Night-Audit.html) in a browser. This offline copy contains all three cases in a single file.
- [Academy build plan](academy/plan.md) lays out a proposed 90-day pilot, the first product decisions and how to add new cases.
- [Instructor pilot kit](academy/pilot.html) includes three unseen exercises, a scoring key and a class record. Use **Save learner file** to share an individual exercise without the answers.
- [Game source and testing guide](game/README.md) covers the three cases, scoring and offline checks.
- [Underwriting guide](research/Hotel-Underwriting-Guide-WC-and-Auto.xlsx) covers 137 decisions for each account segment, 27 interview scenarios and 65 reference entries.
- [Try three numerical scenarios](research/hotel-underwriting.html) on room closures, guest claims and storm limits. Open the file locally.
- [Game brief](curriculum/game-brief.md) connects the two playable disciplines to the underwriting guide.
- [Training index](curriculum/underwriting.json) records the three tier-specific treatments and original workbook row for every decision. Rebuild it with `python3 curriculum/extract.py` using the included workbook.

## Research library

1. [How to underwrite a hotel portfolio](research/01-hotel-underwriting.md)
2. [Evidence sources and account sizes](research/02-evidence-and-segments.md)
3. [Workers’ compensation and commercial auto](research/03-workers-comp-and-auto.md)
4. [First edition of the guide](research/archive/Hotel-Underwriting-Source-Guide.xlsx)

The notes preserve the original research discussion. The expanded workbook is the working reference. For U.S. hotel accounts, small business means under $10M in annual revenue, middle market means $10M through $1B and large means above $1B. Apply portfolio checks to more than 100 locations even at lower revenue. Cases use fictional numbers and simplified policy language for training.

## Project conversations

These links require access to the original T3 Code workspace.

- [Underwriting Hospitality Property Risks](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/2e09dc9f-242f-45d7-9389-d5619839fac8)
- [Hotel Underwriter — Property & Casualty Training Game](t3-thread://v2/b664a8fe-6898-4fea-b793-813056f22934/mcp:launch:56247d2568b6e889167c47874112e616d4cc570858e60c76823d5589457e9789)

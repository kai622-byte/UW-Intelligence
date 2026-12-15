<img src="assets/icon.svg" width="64" height="64" alt="">

# Underwriting Intelligence Lab

UW Intelligence supplies investigation methods for Property and Casualty underwriting. The first implementation focuses on U.S. admitted retail submissions. Its Python library scopes seven specialties across five lines and applies evidence rules to selected hotel questions.

## Try the seven underwriting principles

From the repository root, run `python3 -m evaluation.workshop` with Python 3.12 or newer. Open the resulting `dist/Agent-Workshop.html` locally. Select **Roof and water** and switch between the survey, notice and combined records. In **Pricing discretion**, remove the rationale or change authority to see when the agent requests further review. The offline viewer replays 15 scenarios computed by the Python package.

For a new run, use the [agent guide](docs/agent-behavior.md). The optional action plan screens supplied material, prioritizes evidence, proposes limited follow-up and checks one pricing option. All results are for human review.

```sh
python3 -m uw_intelligence examples/investigations/hotel-survey.json --agent --pricing examples/pricing/hotel-promise.json --brief
```

## Run a hotel investigation

With Python 3.12 or newer, run these commands from the project root.

```sh
python3 -m uw_intelligence examples/investigations/hotel-casualty.json --brief
python3 -m uw_intelligence examples/investigations/hotel-overflow.json --brief
python3 -m uw_intelligence examples/investigations/hotel-vendor.json --brief
```

The same shuttle exposure leads to an open question, a supported discrepancy for review or corroboration for sampled trips as the records change. The examples supply reviewed labels. The engine runs offline and makes no underwriting disposition.

- [Read the five hotel investigation briefs](docs/hotel-investigation-briefs.md)
- [Investigation engine and case walkthroughs](docs/investigation-engine.md)
- [Read-only UW Workbench adapter and verification](docs/workbench-investigation.md)
- [Property and Casualty method drafts](integration/hotel_skills/README.md)
- [Paired evaluation packets and scoring](evaluation/README.md)

## Try the manual submission review

Open [UW Intelligence · Submission Review](intelligence/phase1b/Submission-Review.html) locally in a browser. On GitHub, download the HTML file first. It runs offline with no installation.

The admitted retail pilot opens with a fictional hotel. Select **Try a sample reply from engineering**, confirm the scope and select **Add record**. Compare the survey with the invoice, record your conclusion and open **Handoff**. Use **New review** for a de-identified account. Save a local JSON file to resume later.

[How the review works](intelligence/phase1b/README.md) covers the seven specialties, evidence states and test instructions. Interviews, historical validation and integration with a live UW Workbench remain future work.

## Underwriting intelligence

- [Admitted retail underwriting decisions](docs/admitted-retail-underwriting.md) describes how evidence, technical pricing, coverage, authority and outcome review fit together in a hotel case.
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

# UW Workbench · Specialty underwriting intelligence
**Architecture review and first implementation candidate** · U.S. commercial P&C · Research edition 0.1

[Open the evidence library](Underwriting-Intelligence.html) · [Review the hotel crosswalk](hotel-crosswalk.md) · [Inspect the catalog](catalog.json) · [Candidate skill archive](Workbench-skills-DRAFT.zip)

I reviewed the private [UW-Workbench main snapshot](https://github.com/kai622-byte/UW-Workbench/tree/10bb86a34dea620e22b6f7da0940fe86b0315232) at commit `10bb86a34dea620e22b6f7da0940fe86b0315232`. The observations below concern that code and its seed content. I did not inspect a deployed tenant’s approved contents, send a submission to a model, write to the database or change the GitHub repository.

## Executive recommendation

Keep the Property and Casualty agents. Give them a shared, versioned list of investigation questions, specialized by actual operations, requested lines and review depth. Let a human see which questions have evidence, which records conflict, which have never been checked and which need a call. Keep appetite, impact on triage, arithmetic and handoff under their existing owners.

**The first product feature I would fund is a review of unanswered material questions beside the existing findings.** A careful agent and a superficial agent can both produce zero discrepancies. The underwriter needs to tell those two files apart.

### A file that illustrates the difference

A hotel submits an empty owned-vehicle schedule. Its site advertises airport transfers. Neither statement contradicts the other. A service can be contracted out. The two records justify an inquiry into the actual operator.

| New evidence | Appropriate display | What changes |
| --- | --- | --- |
| Only a hotel advertisement | Open question under HT-A01 | Identify who covers scheduled and overflow trips. No allegation or inferred owned vehicle. |
| Executed agreement and trip register match all rides for the period | Consistent for sampled dates | Record scope and date. Review employee errands separately under HT-A04. |
| Signed application explicitly says the vendor handles every ride. A dated dispatch record shows hotel staff drove overflow guests. | Candidate discrepancy with both citations | Confirm entity and period, then let a person review the discrepancy. No automatic finding of uncovered passenger use. |
| Vendor document belongs to a similarly named property | Source check needed | Do not attach it to the insured. Return to the unresolved question. |
| A new trip register arrives after the review | Recheck | Preserve the earlier comparison and reopen affected items. |

The same event can inform employee travel under workers’ compensation, actual vehicle use under auto and the underlying schedule under excess. Link the event once. Preserve distinct claimants, employer relationships and coverage questions.

## How your implementation works today

| Stage | What the repository does | Why it matters |
| --- | --- | --- |
| Start | A person runs one or both agents during triage or review. Code routes GL, auto, workers’ compensation and excess to Casualty and commercial property to Property. Each run is pinned to a skill version. [Workflow](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/workflow/agent.py#L1-L25) · [Routing](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/kinds.py#L1-L35) · [Start](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/work.py#L137-L180) | Preserve the two disciplines. Mixed operations can activate several industry references in one run. |
| Runtime | A managed agent session receives the submission reference and relevant lines. The checked-in definition selects `claude-opus-5-5`, high effort, and gates web access. Custom tools run inside Workbench. [Definition](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/definition.py#L1-L55) · [Session](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/managed.py#L1-L16) · [Initial prompt](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/work.py#L246-L251) | Astra can help author and test the library without changing your runtime provider. |
| Instructions | The agent lists skills, opens approved Markdown on demand, reads standing, reconciles records and invokes playbook review. The agent cannot price, calculate or decide. [Instructions](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/instructions.py#L35-L110) · [Tools](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/tools/__init__.py#L1-L36) | Keep investigation methods in skills. Put numerical rules in reviewed code and approved configuration. |
| Knowledge | The seed has seven skills per agent. Casualty includes six industry notes. Hospitality combines restaurants with lodging. Real estate groups several property operations. Property has cross-industry methods for occupancy, schedules, losses, hazard findings and public verification. [Seed catalog](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/synth/uw_synth/inputs/skills/README.md) · [Industry selector](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/synth/uw_synth/inputs/skills/casualty/industry-notes/SKILL.md) · [Property method](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/synth/uw_synth/inputs/skills/property/occupancy-and-operations/SKILL.md) | Preserve wholesale and retail coverage. Add separate restaurant, residential, commercial landlord and transportation references. |
| Evidence | Workbench issues references for documents, facts, earlier terms, outside findings, grades, losses and web evidence. It checks each side of a finding against what that run received. An unverified side weakens the whole finding. [Ledger](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/ledger.py#L1-L29) · [Checks](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/checks.py#L144-L205) · [Finding](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/findings.py#L46-L91) | Preserve exact quotes and provenance. A matched quote alone cannot prove correct entity, date or interpretation. |
| Policy and decision | The playbook reader uses submission documents and eligible outside findings, including checked web words. It excludes the agent’s own findings. A separate controlled process may rescore flags. The workbench stops at human handoff for rating. [Reader](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/guide/spotting.py#L112-L144) · [Invocation](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/tools/playbook.py#L1-L65) · [Product rules](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/AGENTS.md#L7-L13) | A new specialty note will not by itself change the appetite score. Preserve this separation. |

The [six stages](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/steps.py#L1-L31) currently implement standing, investigation and playbook review. Dedicated outside-data gap filling, next-step recommendation and schedule modification show as unavailable. Enabled web investigation and reading existing outside findings are already possible during investigation. Treat these as distinct capabilities.

## Where the mechanism needs improvement

### 1 · Make completion mean something specific

**Reproduced using the repository’s own step function.** I supplied a synthetic finished ledger with only `get_standing`, `list_documents` and `get_playbook_flags`. It returned “done” for stages 1, 2 and 4. The ledger contained no document page, comparison or `start_playbook_reading` call. This demonstrates how status is computed. It does not establish that a real production run skipped work. [Step calculation](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/steps.py#L34-L82) · [Closing a run](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/work.py#L662-L710)

First, distinguish “tools ran” from “material questions reviewed.” For stage 4 require a successful playbook invocation, including the existing reuse result for a current reading. A no-change outcome is legitimate. For stage 2 show relevant criteria with supporting records, explicit open questions and unexplored areas. Never require a minimum number of adverse findings.

A finished run currently retires prior findings for that agent. A failed or capped one does not. Before narrowing future runs to a subset of criteria, define how unaffected earlier findings stay visible. [Retirement](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/findings.py#L110-L130)

### 2 · Separate a missing record from a contradiction

The current [recording function](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/findings.py#L46-L91) requires at least two sides. Retain this protection. Extend the existing missing-fields view where possible. Add a separate criterion review for gaps outside appetite rules, such as an undocumented relief driver. Never create an artificial second side or turn absence into a negative fact.

A proposed review stores the organization, submission, run and library version, stable criterion ID, line, operation, subject or cohort, period, source references, comparison state, reason, reviewer and timestamp. Use underlying document identity to detect duplicate evidence. Two extracts from the same original record do not automatically provide independent support. Distinguish supporting passages on a single document from separate sources.

The [local reference implementation](review.py) demonstrates unreviewed, open question, source check needed, awaiting comparison, reconciled, discrepancy for review, recheck and inapplicable with reason. Its inputs are hypothetical checked source identities and supplied comparison results. It neither verifies primary documents nor makes coverage decisions.

### 3 · Route by exposures, size and complexity independently

The [insured field schema](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/extraction/fields.py#L136-L155) already carries industry description, codes, annual revenue, payroll and employee count. The [standing response](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/tools/reading.py#L54-L94) exposes an [appetite tier](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/enums.py#L453-L468). Do not reuse that field for size.

| Input | Treatment for this project |
| --- | --- |
| Actual activities | Confirm from operations, entities and documents. Allow multiple activities. A restaurant lease on a hotel schedule can create Property exposure without making the hotel the restaurant operator for liability. |
| Annual revenue | Use confirmed consolidated annual USD revenue. Below $10M is small, $10M through $1B inclusive is middle, above $1B is large. Missing, disputed or incomparable figures keep an unknown segment. These are research conventions, subject to carrier approval. |
| Location count | More than 100 distinct in-scope operating locations adds portfolio procedures at any revenue. Resolve duplicates and distinguish buildings from locations. An incomplete schedule leaves the count uncertain. |
| Large casualty | Allow a person to select this level at any size when layered limits, significant retained risk, fleet severity, multi-state labor or acquisitions warrant it. It deepens only requested casualty lines. The selection does not reclassify revenue or imply adverse appetite. |
| Requested lines | Use the existing line router. Keep the common entity and loss foundation once per plan. An underlying auto question on an excess-only file belongs to excess analysis. It does not activate a full auto investigation. |

**Example.** A $65M contractor with twelve jobs, a project program and retained losses remains middle market. Its Property review follows construction phase, existing works and stored values. Selecting large casualty adds questions about project enrollment, retained claims administration, liability tower continuity and exhaustion. A $65M property manager with 120 locations separately triggers portfolio reconciliation.

### 4 · Validate the semantic connection

The [tool schema](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/tools/recording.py#L94-L118) offers every line enum. The recording function checks membership in the enum. Add a server-side match against the particular agent’s assigned lines whenever a line is supplied. Retain valid account-level findings without a line. Cross-reference evidence from another line, but assign the ultimate finding to the proper reviewer.

Resolve scope before treating opposite statements as conflicting. Check legal entity, role, site, time, units, source lineage and attribute. “No owned trucks” and “rents trucks” can both be true. Preserve a stale or failed source state. Protect personal records and search restrictions already in the instructions.

### 5 · Control cost and testing

The [default settings](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/settings.py#L24-L34) and [run time limit](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/work.py#L82-L99) bound a run. The [playbook model call](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/tools/playbook.py#L1-L10) is outside that cap. Record end-to-end cost, total pages and separate playbook calls. On large schedules reconcile all rows with approved code, then investigate named exceptions and concentrations. Do not paste the entire research library or a full location schedule into each model context.

The [existing agent case fixture](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/synth/uw_synth/inputs/agent-cases.json) has 28 expected finding rows across four cases. I counted 13 GL, seven auto, six workers’ compensation and two without a line. This particular fixture has no expected rows explicitly marked Property or excess. Other tests may exercise those lines. Add cases that test reasoning and supported silence.

## What I built alongside Workbench

- **175 candidate checks** across the library. There are 34 reusable checks, 127 activity-specific checks and 14 complex program checks. By line, there are 48 Property, 27 GL, 37 workers’ compensation, 36 auto, 22 excess and five account foundations. These are distinct library totals across all seven sectors. Each account sees a relevant subset.
- **35 activity and line combinations** specify an interview owner, why the issue matters and the unit to investigate. Each question includes a starting record, comparison record, interview prompt, scope extensions and source limits. The [offline guide](Underwriting-Intelligence.html) supports mixed operations, search, print and CSV export. The public sources are references for people, with no new automated connectors.
- **A crosswalk for all 137 original hotel decisions.** 87 map to comparison methods, 19 have partial matches, 12 need specialist handling, 12 remain with human reviewers, five call for controlled calculations and two concern technical pricing outside the product. This is an editorial mapping, not a measured accuracy result. [Inspect each decision and workbook row](hotel-crosswalk.md).
- **Two new method skills in a full candidate version.** One for each agent, each called `specialty-evidence` within its own folder. The [draft ZIP](Workbench-skills-DRAFT.zip) preserves the 14 repository skills and all existing file bytes and adds 25 Markdown files, including the two indexes. The parser accepted 16 skills and 52 loadable files. The top-level README is ignored. All added files fit one reader page and raised no figure warnings under the repository scanner. [Baseline and change hashes](manifest.json).

### What the ZIP changes and what still requires code

The ZIP supplies additional methods through existing skill discovery. The model still chooses which available references to open. It will not add routing fields, enforce thresholds, supply new source connectors, persist unanswered questions, compute metrics or update the completion algorithm. The separate offline selector demonstrates the proposed routing. The revenue boundaries stay out of skill Markdown.

**The skill loader creates a whole new draft version.** The repository seed is not proof of the currently approved content in any deployed organization. Before uploading, compare every active file against the [manifest](manifest.json). Rebuild from the actual current two-folder baseline where it differs. Preserve local revisions and the prior approved set for rollback. Use an isolated pilot tenant and the existing configuration owner and approver workflow. [Loader](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/agent/skills.py#L345-L385) · [Upload route](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/routers/agent_config.py#L217-L236) · [Configuration screen](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/web/src/pages/cuo/skills.tsx#L80-L132) · [Seed workflow](https://github.com/kai622-byte/UW-Workbench/blob/10bb86a34dea620e22b6f7da0940fe86b0315232/api/app/seed/agent.py#L1-L48)

## Proposed implementation order

1. **Baseline and content pilot.** Freeze the approved baseline, use the same synthetic submissions and model settings for both versions, record which notes were opened and compare findings, irrelevant requests, source accuracy, reviewer minutes and cost. Include unattractive and well-controlled risks. A new skill being available says nothing about whether it was used.
2. **Review visibility.** Amend the Workbench contract for a versioned scope and criterion-state model. Begin with read-only candidate metadata in the standing response and a review panel using existing missing fields and findings. Keep these states out of scoring. Link relevant cross-line questions by event ID. Require authorized human dispositions and log changes. Apply the existing organization, access, deletion and supersession rules.
3. **Completion and controls.** Test line assignment, distinct record origins, scope changes, missing evidence and failed lookups. Version any changed agent instructions or tool schema and update the locked tests. Keep prior results visible on a capped run or partial rerun. Use an explicit contract change if a new recording action is needed.
4. **Quantitative services.** Add a tested comparison to the existing loss or schedule services only after agreeing the data contract. Start with crashes versus claimants and like-period exposure denominators. Use source-tagged numbers, units and date boundaries. Mark missing or unusable input as indeterminate. Keep rating, pricing and autonomous decisions outside this project.

### First pilot files

| Fictional submission | Expected behavior | False conclusion to catch |
| --- | --- | --- |
| $7M hotel with contracted shuttle | Ask about relief trips. Record a contradiction only with a vendor-only claim and verified counterevidence. | Hotel owns a shuttle because a website offers rides. |
| $8M restaurant with a new fryer | Identify menu and service-report mismatch, then check documented installation date. | A general kitchen certificate establishes protection of a later addition. |
| $40M apartment operator with repeated leaks | Link unit tickets to a riser and distinguish an open issue from a closed repair. | Every complaint equals an insured loss. |
| $65M contractor with a project program | Check enrollment period against payroll and completed operations. Use large-casualty depth on request. | All corporate and subcontract work is enrolled. |
| $150M manufacturer with temporary labor | Verify task, employer, agency and recordkeeper. Link component lots to users. | Agency payroll alone determines every obligation. |
| $380M commercial landlord with 110 sites | Keep middle-market revenue and add portfolio work. Distinguish tenant-controlled restaurant operations. | Every tenant’s payroll and sales belong to the owner. |
| $1.2B transportation group with three claimants in one crash | Keep one event, three claimant costs and open questions about exhaustion. | Three claimants establish three collisions. |

For every file create a matched version where the initial concern is resolved. Have Property and Casualty reviewers pre-label required evidence, valid alternatives and unacceptable assertions before testing. Compare against the approved baseline. Treat any invented citation, cross-tenant disclosure, autonomous decision or pricing output as a stop condition. Review misses by industry, line and depth. Report raw counts for a small pilot.

## Source use and limits

The design uses U.S. operating assumptions and fictional scenarios. Verify policy wording, state rules, governing dates and actual organizational instructions with the responsible specialists. The source directory distinguishes case evidence from background. For example, use [OSHA establishment search guidance](https://www.osha.gov/help/establishment-search) for inspection history and [OSHA recordkeeping guidance](https://www.osha.gov/laws-regs/regulations/standardnumber/1904/1904.31) to frame supervision questions. Obtain actual payroll, injury and insurer records separately.

For an applicable motor carrier, cross-check the [SAFER Company Snapshot](https://safer.fmcsa.dot.gov/Companysnapshot.aspx) and follow [FMCSA’s current operating authority instructions](https://www.fmcsa.dot.gov/faq/how-can-i-check-status-my-operating-authority-mcffmx-number-registration-andor-application-and). For local records use the correct jurisdiction. [NYC building records](https://www.nyc.gov/site/buildings/dob/find-building-data.page), [housing records](https://www.nyc.gov/site/hpd/about/hpd-online.page) and [restaurant inspections](https://portal.311.nyc.gov/article/?kanumber=KA-01057) illustrate distinct sources. [Google’s imagery guidance](https://support.google.com/earth/answer/6327779?hl=en) explains why dates need checking. A review or image is a lead. Use dated operating evidence to settle it.

## Verification and reproducibility

[Build script](build.py) · [Planner](review.py) · [Checks](verify.py) · [Review data](criteria.psv) · [Interview patterns](patterns.psv) · [Source directory](sources.psv) · [Mapping input](hotel-links.psv) · [Interface template](explorer.template.html)

From this directory with Python 3.11 or newer, run `python3 -B build.py` to refresh the guide and catalog. Supply the path to the two-agent skills root as an argument to recreate the complete ZIP and its manifest. Run `python3 -B verify.py` for local checks. Pass the Workbench repository root to the verification script using its Python environment to call the actual loader, line routing, pagination, figure checks and step function.

The local tests covered 140 combinations of sector, requested line and depth including unknown revenue, plus boundary cases, portfolio scope, mixed activities, evidence states and archive integrity. The browser check exercised all activity, line and depth views, mobile layout and CSV download. This is offline engineering verification. No model accuracy, production effectiveness, database approval or insurer adoption was tested.

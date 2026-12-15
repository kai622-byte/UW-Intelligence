# UW Intelligence investigation engine

**Version 0.2.0 · U.S. admitted retail · Local pilot**

A submission can have zero recorded discrepancies and still leave an important question unanswered. The engine keeps the open question visible, identifies which requested lines it affects and preserves the evidence that prompted it. It uses the [existing Phase 1 catalog](../intelligence/phase1/knowledge.json). UW Workbench remains responsible for the user interface, authorized records and underwriting workflow.

## Foundational design principles

[Investigate broadly, then pursue material issues deeply](admitted-retail-underwriting.md#agreed-principle-3--investigate-broadly-then-pursue-material-issues-deeply). Every applicable check gets an initial review. The evidence determines which questions merit deeper work.

[Verify related statements first](admitted-retail-underwriting.md#agreed-principle-4--verify-related-statements-first). When evidence conflicts, investigate linked operations and obtain a supported explanation before deciding whether to widen the review. Record the connection and the reason for widening or stopping.

In Case 2, verify who drove trip 181, whose vehicle was used and how the hotel handles overflow. In Case 3, an alternative file supports vendor operation for Seaport's November airport trips. Close that operator question within its scope. If the original conflicting record also appears in a live file, reconcile it before closing. In either case, [measure hired and non-owned auto exposure](admitted-retail-underwriting.md#measuring-hired-and-non-owned-auto-exposure) separately across the account.

[Match each conclusion to the evidence](admitted-retail-underwriting.md#agreed-principle-5--match-each-conclusion-to-the-evidence). Before extending a conclusion, verify common practices and controls across locations. Select additional records based on severity, operational variation and control reliability. In Case 4, a west-wing invoice supports the work described there. It leaves the east-wing roof history and the cause of water entry open.

[Investigate why the incumbent is leaving](admitted-retail-underwriting.md#agreed-principle-6--investigate-why-the-incumbent-is-leaving). Prioritize independent verification when an established, substantial writer of the relevant line exits unexpectedly. Assess broker history and market conditions while checking for connections to physical findings. Keep the documented placement reason separate from each exposure finding.

In Cases 4 and 5, test each new document independently. Adding only the territorial notice should resolve placement and leave roof and water unchanged. Adding only the survey should flag the roof discrepancy and leave placement and water open. Neither record establishes the cause of water entry. The fictional file identifies no incumbent, so its scale and experience remain unknown.

[Limit credit to the benefit during the policy term](admitted-retail-underwriting.md#agreed-principle-7--limit-credit-to-the-benefit-during-the-policy-term). In the Case 5 pricing exercise, track the east-wing replacement promise separately from evidence of completed work and evidence that water entry has stopped. Keep the water question open until the cause and effectiveness of the repair are established. Pass timing and remaining exposure to pricing for review.

The [optional agent plan](agent-behavior.md) screens available text and uses reviewed facts and host assessments to prioritize records, limit extensions, suggest samples, prioritize incumbent research and request exposure measurements. It also supports a separate [pricing review](pricing-review.md). Retrieval from live sources, automatic exposure estimation and persistent tracking of improvements remain outside the pilot.

## Walk through one account

Alder Quay Hotels is fictional. The Seaport Hotel file covers November 2026. Each example is a complete snapshot for one agent. Run these commands from the project root with Python 3.12 or newer. No external packages or model keys are needed for replay.

```sh
python3 -m uw_intelligence examples/investigations/hotel-casualty.json --brief
python3 -m uw_intelligence examples/investigations/hotel-overflow.json --brief
python3 -m uw_intelligence examples/investigations/hotel-vendor.json --brief
python3 -m uw_intelligence examples/investigations/hotel-property.json --brief
python3 -m uw_intelligence examples/investigations/hotel-survey.json --brief
```

| File | Evidence supplied | What changes |
| --- | --- | --- |
| [Initial casualty review](../examples/investigations/hotel-casualty.json) | No owned vehicles. The hotel advertises airport transfers. | One question goes to the dispatcher about scheduled and overflow rides. Either statement could be accurate. |
| [Staff trip](../examples/investigations/hotel-overflow.json) | The signed supplement assigns every trip to the vendor. Trip 181 shows a hotel employee drove. | Flag the operator discrepancy for review. Add driver authorization and payroll duty checks. Leave vehicle ownership unresolved. |
| [Vendor confirmation](../examples/investigations/hotel-vendor.json) | In this alternative, an agreement and the trip register support a vendor service. | Stop asking who operated the reviewed rides. Employment, insurance and contractual duties remain separate. |
| [Initial property review](../examples/investigations/hotel-property.json) | Reported exit, full roof replacement claim, west wing invoice and recurring water incidents. | Ask for the incumbent's position, roof evidence for other sections and the incident history. A partial invoice alone establishes no contradiction. |
| [Survey and notice](../examples/investigations/hotel-survey.json) | A survey documents the original east roof. A matching territorial withdrawal notice arrives. | The survey raises the specific discrepancy. The notice explains the placement. The water question remains open. |

The staff trip prompts checks under commercial auto, workers’ compensation, general liability and excess. Removing a line removes its checks. A submission requesting excess alone gets the underlying transport question under H128. No unrelated auto investigation is created.

## API and scope

Use `python3 -m uw_intelligence FILE` for JSON, `-` for standard input, or `--check H084` on the casualty file for one method and its evidence sources. Build locally with `uv build`. The wheel includes the catalog and the `uw-investigate` command.

- [catalog.plan](../uw_intelligence/catalog.py) accepts one or more operations and Workbench line names. It projects up to 546 distinct checks across the seven specialties. It keeps account-wide checks, deduplicates shared IDs and omits the two out-of-scope hotel pricing records. Candidate checks are possible inquiries. A user can choose to investigate a subset.
- [engine.lookup](../uw_intelligence/engine.py) returns an in-scope comparison or partial method. Human, specialist and calculation methods remain with their owners. A public source in the catalog tells the reviewer where to check. It carries no evidence about the applicant.
- [engine.investigate](../uw_intelligence/engine.py) applies [review methods](../uw_intelligence/methods.py) to a complete trusted snapshot. Placement applies across specialties. The current technical branches cover hotel passenger transport, roof work and repeated water events. The other specialties have scope planning and evidence guidance.
- [workbench.review_run](../uw_intelligence/workbench.py) is an optional host-side integration function. The [Workbench contract](workbench-investigation.md) describes its trust boundary and tests.

### Snapshot input

Use `admitted-retail.investigation.v1` as the contract. Supply a de-identified `reference`, one `agent` (`property` or `casualty`), `sectors`, all requested `lines`, and one `subject` with nonblank entity, site and period strings. Use a new snapshot for each relevant subject. Keep each subject's history separately. The engine has no storage and does not supersede prior reviews.

Optional `annual_revenue_usd` is a confirmed nonnegative USD decimal string. Below $10M selects small business, $10M through $1B inclusive selects middle market, and above $1B selects large. Unconfirmed revenue stays null. More than 100 distinct `locations` applies large review across lines. The `large_casualty` boolean applies large depth only to requested casualty lines. Neither override changes the revenue band.

The optional `observations` list contains reviewed, exact page excerpts. The CLI trusts the entered labels and verification fields for offline testing. Its input is different from a saved Phase 1B browser file. Do not send a browser save or unchecked model output directly to this interface.

| Observation field | Meaning |
| --- | --- |
| `code` | A reviewed reading from the vocabulary below. Matching words alone cannot confirm it. |
| `document`, `page`, `quote` | Run-local document reference such as D2, positive page number and exact excerpt. |
| `subject` | The verified entity, site and period of the record, or null when unconfirmed. |
| `basis` | Canonical comparison scope within a topic. Match the same service, building and work date, or policy request and share. Use null if unresolved. Multiple bases for one topic require separate reviews. |
| `origin` | Original source identity. Forwarded copies share it. Only the host assigns this field. |
| `evidence`, `stale` | Host verification result (`verified`, `not_found`, `unevidenced`) and a boolean for changed evidence. |

| Topic | Codes and interpretation |
| --- | --- |
| Placement | `reported_exit` records a producer's report. `withdrawal_notice` requires an applicable, dated incumbent notice. `renewal_offer` requires an actual offer. Match the same term, version and coverage. |
| Roof | `full_roof_reported` is a claim for all sections. `wing_invoice` documents work on one section. `survey_partial` and `survey_complete` describe inspected scope after the stated work. Match the same wing when comparing limited work. |
| Water | `repeat_water_events` requires separate events after checking for duplicates and continuing repairs. |
| Passenger transport | `no_owned_vehicles` concerns ownership only. `service_advertised` establishes an advertised service. `vendor_only_statement` must cover every relevant trip. `employee_trip` identifies an actual staff trip. `vendor_contract` and `vendor_only_register` refer to the same provider and reviewed service, including relief trips. |

### Reading the result

The output identifies the engine and catalog version and catalog SHA-256. Each issue keeps its topic, basis, state, rationale, scoped checks, owner, question and source excerpts. `held` isolates stale, unverified and unmatched records without echoing their content. A conflict requires different documents, different original identities and different excerpts. These checks cannot establish independence or factual accuracy by themselves.

The first question prioritizes supported discrepancies, unresolved source checks, then open inquiries in the fixed order of the methods. This ordering is a pilot assumption. A null next question means the active methods have no further ask. Each linked criterion still requires human review. The output lists untouched starting checks separately and gives the overall candidate count. No automatic review completion, pricing, score, appetite or disposition follows.

## Regression and evaluation

Run `python3 -m unittest discover -s tests -v` for local checks. Tests that require the Workbench code are optional and skip when its environment is absent. [Paired evaluation](../evaluation/README.md) provides separate packets and a scoring procedure for later blinded runs. Synthetic regression results cannot establish an improvement in human or agent performance.

# How the agent applies the seven principles

The local agent turns a reviewed submission into prioritized work for an underwriter. Each run uses a complete snapshot. Pass new evidence in a fresh run to reproduce what changed. There is no network access, record mutation, quote, bind, price change or broker transmission.

## Run an investigation

Run these commands from the repository root with Python 3.12 or newer. Omit `--brief` for the JSON record.

```sh
python3 -m uw_intelligence examples/investigations/hotel-casualty.json --agent --brief
python3 -m uw_intelligence examples/investigations/hotel-overflow.json --agent --context examples/assessments/transport-request.json --brief
python3 -m uw_intelligence examples/investigations/hotel-vendor.json --agent --context examples/assessments/transport-sampling.json --brief
python3 -m uw_intelligence examples/investigations/hotel-property.json --agent --context examples/assessments/established-incumbent.json --brief
python3 -m uw_intelligence examples/investigations/hotel-survey.json --agent --pricing examples/pricing/hotel-promise.json --brief
python3 -m uw_intelligence --pricing examples/pricing/hotel-discretion.json --brief
```

For an offline walkthrough, run `python3 -m evaluation.workshop` and open `dist/Agent-Workshop.html`. The viewer switches between precomputed outputs from the same functions. The final pricing exercise uses a separate property file. Rebuild after changing the examples or rules.

## What changes a decision

| [Principle](admitted-retail-underwriting.md) | Behavior | Example |
| --- | --- | --- |
| 1. Discretion below target | Check evidence, rating support, floor, authority and rationale independently. | The $112,000 proposal goes to discretionary review above the $108,000 floor. The $120,000 target remains intact. |
| 2. Preserve commercial judgment | Keep commercial reasons, rating support and broker estimates distinct. | Remove the commercial reason and the agent requests it. A different broker estimate alone leaves the technical calculation unchanged. |
| 3. Investigate broadly | Screen every scoped criterion against supplied text. Reserve an external question for a documented, material gap after available checks. | One airport shuttle question covers four casualty lines. An unresolved lead prompts a page review first. |
| 4. Investigate related records | A supported conflict adds related checks. A broader review needs a documented connection. | A staff trip prompts authorization, payroll, valet and hired or non-owned auto checks within assigned lines. Vehicle ownership and frequency remain unproven. |
| 5. Respect the scope | Stop the resolved question for the sample. Separately decide whether to verify other locations, expand sampling or stop sampling. | November vendor records leave the other hotels' backup procedures unknown. High seasonal variation directs the next sample to peak periods. |
| 6. Verify the incumbent's position | Prioritize an unexplained exit by an experienced writer. Keep the physical review open in parallel. | The notice resolves placement. The survey establishes a roof discrepancy. Neither proves the cause of water entry. |
| 7. Limit improvement credit | Keep a possible term benefit separate from supported credit and the unadjusted result. | The hypothetical midyear repair shows $60,000 possible savings and $0 supported credit. |

## Inputs and trust

Call `uw_intelligence.agent.run_agent(snapshot, context=None, pricing=None)` in trusted host code. The [snapshot and evidence rules](investigation-engine.md#snapshot-input) apply. The original `investigate` API and CLI without `--agent` still return the evidence review.

**Unclassified material.** An optional `pages` list contains exactly `document`, `page` and `quote` per excerpt. Use a run-local D reference for a submission page or W for an authorized, low-cost external excerpt already collected by the host. Include only current, permitted excerpts still to review. The agent does no live fetching. For example, try the unlabelled test packet below.

```sh
python3 -c 'import json; from evaluation.compare import packet; print(json.dumps(packet("A")["packet"]))' | python3 -m uw_intelligence - --agent --brief
```

The screen searches English title terms and selected hotel phrases. Matches can miss paraphrases or flag negations. They trigger a review of the source page. Empty matches leave checks unreviewed. Once reviewed, remove that excerpt from the unclassified list and supply any supported observations under the host's evidence rules. A later page lead can pause closure or a draft request. The [Workbench adapter](workbench-investigation.md#opt-into-the-action-plan) uses its own run ledger.

**Host assessments.** Optional [examples](../examples/assessments) are fictional variations. Match `reference` and `subject` exactly. Under `topics`, key each assessment by a current issue and supply its exact `basis` and a nonempty `reason`. Unspecified facts stay unknown. The host verifies these inputs each time and keeps them outside model control.

- `impact` accepts `eligibility`, `pricing`, `terms`, `authority`, `limited` or `unknown`. `search` defaults to `pending`. Use `exhausted` only after checking available internal and authorized external sources. Only the first four impacts qualify for a reviewable draft. Underwriters decide whether to send it.
- To expand a discrepancy beyond related checks, supply `extension` as `inadequate_explanation`, `recurring` or `shared_control` and describe the `connection`. These assessments cannot establish a discrepancy.
- For physical or operational sampling use `severity` (high or ordinary), `variation` (high or low), `controls` (weak or reliable) and `common_practice` (verified or different). Broad sampling recommendations never change the original finding.
- For placement, `incumbent` may be `established_in_line`, `specialist_on_account` or `unknown`. Either positive assessment requires an assigned `line`, `source` and `period`. `broker` may be firsthand, indirect or unknown. `market` may be withdrawal_reported or unknown. The fictional baseline identifies no carrier.

**Pricing.** Use the [pricing contract](pricing-review.md) separately or pass a matching reference, subject and assigned line to the combined review. Unresolved exposure work for the line can block discretionary review, even when the host considers the risk understood. Broker estimates and carrier standing never change a supplied indication. Unchecked catalog entries stay visible. The host remains responsible for confirming completion of all material review outside the modeled topics.

## Reading the result

The `admitted-retail.agent.v1` result contains `investigation` (the original evidence review), `assessments`, `screening`, `actions` and optional `pricing`. Follow the ordered actions for the next step. The nested investigation's `next_question` is a candidate from the underlying evidence comparison. Only `actions[].draft` designates a question ready for human review. Held sources need verification first. Active tasks can run in parallel. A stop applies only to the stated subject and basis.

Seven specialties share screening and placement. Detailed evidence comparisons focus on hotel transport, roof work and water incidents. The tests exercise fictional cases, controlled changes and the optional Workbench snapshot. They measure software behavior. Real underwriting performance remains unvalidated.

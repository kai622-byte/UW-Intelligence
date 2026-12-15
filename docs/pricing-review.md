# Reviewing an admitted retail pricing option

[Principles 1, 2 and 7](admitted-retail-underwriting.md) govern a single proposal. The reviewer sees what the proposed terms earn, which checks remain, and whether a below-target option warrants consideration. The engine preserves the supplied technical target. The authorized underwriter owns the decision.

## Try the two fictional examples

Run from the repository root with Python 3.12 or newer.

```sh
python3 - <<'PY'
import json
from pathlib import Path
from uw_intelligence.pricing import review_pricing

for path in sorted(Path("examples/pricing").glob("*.json")):
    result = review_pricing(json.loads(path.read_text()), blockers=[])
    print(path.name, result["state"], result["expected_result"], result["improvement"])
PY
```

* [Discretion at $112,000](../examples/pricing/hotel-discretion.json) is a separate worked example. It earns $3,360 after costs, clears the $108,000 floor and retains the $120,000 target. The result is `discretion_review`. For this example, the $84,000 loss input includes claims handling and net reinsurance. Other costs include the $24,640 acquisition and overhead allowance at this premium.
* [Seaport roof promise](../examples/pricing/hotel-promise.json) extends the [survey case](../examples/investigations/hotel-survey.json). The proposed $950,000 produces a $20,000 expected loss. The July date, certain completion, even monthly exposure and $120,000 full-term benefit are optimistic assumptions. The $60,000 sensitivity earns $0 credit. Causation remains unresolved, the floor is unknown and the state is `needs_evidence`.

## Host contract

Supply human-checked or system-of-record inputs. The caller verifies freshness, rating support, applicable authority and the adequacy of the rationale. The function checks structure and routes the review. It cannot authenticate a statement. Keep model-generated assertions outside this trusted interface.

* Provide `reference`, `line`, `terms_version`, `policy_start` and `policy_end`. Dates use YYYY-MM-DD with expiration excluded. Include the matching investigation `subject` (entity, site, observation period) for combined review. The observation period can precede the policy period. Pass unresolved material issues for the same line independently as `blockers`. The empty list above exercises the standalone examples.
* Record `premium`, `technical_target`, `economic_floor` and optional `broker_estimate` for the same terms. Use plain USD decimal strings with up to 14 whole digits and two decimal places. Premium and target must be positive. Use null or omit unknown values. The broker estimate supplies context only.
* Provide `expected_losses` and `other_costs` for this option to compute `expected_result` and `margin_pct`. Recalculate costs for changed terms. Missing costs leave the result unknown. `adequacy_pct` equals 100 times premium divided by target. Display values round half up to two places. Comparisons use the original amounts.
* A nonempty `rating_support` identifies the validated basis for this exact premium. Leave it null until confirmed. Supply `risk_understood` and `within_authority` as booleans or null. Provide the underwriter's separate `economic_rationale` for accepting a lower return. The caller must retain the original file and decision record.

The first unmet condition determines `state`. The `reasons` array preserves all open conditions in order.

| State | Human follow-up |
| --- | --- |
| `needs_evidence` | Resolve material blockers and confirm risk understanding. |
| `needs_pricing` | Obtain a missing price, target or floor, or clarify treatment of a premium exactly at the floor. The example grants discretion strictly above it. |
| `needs_rating_support` | Document support under the applicable rating plan. |
| `below_floor` | Test a viable premium or revised structure. |
| `needs_authority` | Verify delegated authority or refer to an authorized reviewer. |
| `needs_rationale` | Document the commercial justification for a shortfall. |
| `discretion_review` | The authorized underwriter can consider the below-target proposal. |
| `target_review` | Review supported terms at or above target. |

## Proposed improvements

An optional `improvement` needs a `description` and `status` of `promised`, `funded` or `verified`. For a sensitivity, supply an `effective_date`, `full_term_savings` (preventable loss in USD), `completion_probability` and `remaining_exposure` (decimal fractions from 0 through 1 with up to eight decimal places). Record the seasonal or uniform assumption in `exposure_basis`. Estimate the remaining share of preventable losses conditional on effective completion. The date enforces the term boundaries. Verified work implies probability one.

**Sensitivity = full-term savings × completion probability × remaining exposure.** Use separate runs for alternative schedules. Effective completion at or after expiration produces zero. Missing assumptions leave an in-term sensitivity unknown.

The `credit` field identifies a potential term benefit for pricing review. A promise alone earns zero. For funded or verified work the host must supply the affected `loss_mechanism`, supporting evidence in `support`, a known loss baseline and explicit `already_reflected: false`. Any unresolved material evidence blocks credit. Even a supported benefit leaves the original result, premium, target and floor unchanged. Reassess actual completion and loss experience at renewal.

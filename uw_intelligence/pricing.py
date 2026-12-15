"""Read-only pricing review for one host-checked set of terms. No price-setting authority."""

import re
from datetime import date
from decimal import ROUND_HALF_UP, Context, Decimal, localcontext

from . import engine
from .catalog import LINES

_SCOPE = {"reference", "line", "policy_start", "policy_end", "terms_version"}
_AMOUNTS = (
    "premium",
    "technical_target",
    "economic_floor",
    "broker_estimate",
    "expected_losses",
    "other_costs",
)
_PRICING = (
    _SCOPE
    | set(_AMOUNTS)
    | {
        "subject",
        "rating_support",
        "risk_understood",
        "within_authority",
        "economic_rationale",
        "improvement",
    }
)
_IMPROVEMENT = {
    "status",
    "description",
    "effective_date",
    "full_term_savings",
    "completion_probability",
    "remaining_exposure",
    "exposure_basis",
    "already_reflected",
    "loss_mechanism",
    "support",
}


def _validate(record, *, text, flags):
    for key in text:
        if record.get(key) is not None and not engine._text(record[key]):
            raise ValueError(f"{key} must be nonempty text or null")
    for key in flags:
        if record.get(key) is not None and type(record[key]) is not bool:
            raise ValueError(f"{key} must be a boolean or null")


def _date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Dates must use YYYY-MM-DD")
    return date.fromisoformat(value)


def _number(value, *, fraction=False):
    if value is None:
        return None
    pattern = r"[01](?:\.[0-9]{1,8})?" if fraction else r"[0-9]{1,14}(?:\.[0-9]{1,2})?"
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError("Use plain nonnegative decimal text for amounts and fractions")
    number = Decimal(value)
    if fraction and number > 1:
        raise ValueError("Fractions may not exceed one")
    return number


def _fmt(value):
    return None if value is None else format(value, "z.2f")


def _benefit(plan, start, end, losses, unresolved):
    """Keep the what-if estimate and supported benefit outside the base indication."""
    if plan is None:
        return None
    if not isinstance(plan, dict) or not plan.keys() <= _IMPROVEMENT:
        raise ValueError("Unexpected improvement fields")
    status = plan.get("status")
    if status not in ("promised", "funded", "verified") or not engine._text(
        plan.get("description")
    ):
        raise ValueError("Supply improvement description and status (promised, funded or verified)")
    _validate(
        plan, text=("exposure_basis", "loss_mechanism", "support"), flags=("already_reflected",)
    )
    effective = _date(plan["effective_date"]) if plan.get("effective_date") is not None else None
    savings = _number(plan.get("full_term_savings"))
    probability = _number(plan.get("completion_probability"), fraction=True)
    share = _number(plan.get("remaining_exposure"), fraction=True)
    if status == "verified":
        if probability not in (None, 1):
            raise ValueError("Verified completion must be certain")
        probability = Decimal(1)
    if savings is not None and losses is not None and savings > losses:
        raise ValueError("Preventable loss exceeds baseline expected losses")
    sensitivity = None
    credit = Decimal(0)
    if effective is not None and effective >= end:
        sensitivity = Decimal(0)
        reason = "The effective date is outside the term. Revisit at renewal."
    elif None in (effective, savings, share, probability) or not plan.get("exposure_basis"):
        reason = "Document timing, completion likelihood, preventable loss and remaining exposure."
    else:
        if effective <= start and share != 1:
            raise ValueError("Work effective by inception has the full term remaining")
        sensitivity = savings * share * probability
        if status == "promised":
            reason = "Track completion and effectiveness. A promise alone earns no credit."
        elif plan.get("already_reflected") is not False:
            reason = "Exclude duplicate credit. Confirm the baseline with pricing."
        elif (
            unresolved
            or losses is None
            or not plan.get("loss_mechanism")
            or not plan.get("support")
        ):
            reason = "Resolve open evidence and verify the affected losses with pricing."
        else:
            credit = sensitivity
            reason = "Review the supported term benefit with pricing and verify it at renewal."
    return {**plan, "sensitivity": _fmt(sensitivity), "credit": _fmt(credit), "reason": reason}


def review_pricing(inputs: dict, *, blockers: list[str]) -> dict:
    """Review one proposal using trusted host inputs and independent investigation blockers."""
    if not isinstance(inputs, dict) or not _SCOPE <= inputs.keys() <= _PRICING:
        raise ValueError("Missing pricing scope or unexpected pricing fields")
    if not all(engine._text(inputs[k]) for k in _SCOPE) or inputs["line"] not in LINES:
        raise ValueError("Invalid pricing identity or line")
    if "subject" in inputs:
        if not engine._subject(inputs["subject"]):
            raise ValueError("Expected a pricing subject with entity, site and review period")
        inputs = inputs | {"subject": inputs["subject"].copy()}
    if not isinstance(blockers, list) or not all(engine._text(b) for b in blockers):
        raise ValueError("Expected a list of investigation blockers")
    start, end = _date(inputs["policy_start"]), _date(inputs["policy_end"])
    if end <= start:
        raise ValueError("Policy expiration must follow inception")
    _validate(
        inputs,
        text=("rating_support", "economic_rationale"),
        flags=("risk_understood", "within_authority"),
    )
    amounts = {k: _number(inputs.get(k)) for k in _AMOUNTS}
    premium, target, floor = (amounts[k] for k in ("premium", "technical_target", "economic_floor"))
    if premium == 0 or target == 0:
        raise ValueError("Proposed premium and technical target must be positive or null")
    below = None not in (premium, target) and premium < target
    unresolved = bool(blockers) or inputs.get("risk_understood") is not True

    # Retain every applicable reason, even when a prior gate controls the next step.
    gates = [("needs_evidence", reason) for reason in blockers]
    if inputs.get("risk_understood") is not True:
        gates.append(("needs_evidence", "Confirm that material exposures are understood."))
    if None in (premium, target, floor):
        gates.append(("needs_pricing", "Obtain a current proposal, target and economic floor."))
    if not inputs.get("rating_support"):
        gates.append(("needs_rating_support", "Document rating support for the proposed terms."))
    if premium is not None and floor is not None:
        if premium < floor:
            gates.append(("below_floor", "Test different terms or seek a viable premium."))
        elif premium == floor:
            gates.append(("needs_pricing", "Confirm carrier treatment of a premium at the floor."))
    if inputs.get("within_authority") is not True:
        gates.append(("needs_authority", "Confirm authority or refer to the authorized reviewer."))
    if below and not inputs.get("economic_rationale"):
        gates.append(("needs_rationale", "Document why the lower return is acceptable."))
    if not gates:
        if below:
            gates.append(
                ("discretion_review", "Underwriter may consider the documented shortfall.")
            )
        else:
            gates.append(("target_review", "Return the supported terms for underwriter review."))

    # Bound precision and rounding independently of the embedding host's decimal settings.
    with localcontext(Context(prec=40, rounding=ROUND_HALF_UP)):
        losses, other = amounts["expected_losses"], amounts["other_costs"]
        result = None if None in (premium, losses, other) else premium - losses - other
        return {
            **inputs,
            **{k: _fmt(v) for k, v in amounts.items()},
            "state": gates[0][0],
            "reasons": [reason for _, reason in gates],
            "adequacy_pct": _fmt(100 * premium / target) if premium and target else None,
            "expected_result": _fmt(result),
            "margin_pct": _fmt(100 * result / premium) if result is not None else None,
            "improvement": _benefit(inputs.get("improvement"), start, end, losses, unresolved),
        }

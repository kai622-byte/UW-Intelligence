"""A stateless, read-only projection of one authorized investigation snapshot."""

import re
from collections import defaultdict

from . import catalog, methods

CONTRACT = "admitted-retail.investigation.v1"
ENGINE_VERSION = "0.2.0"
DISCIPLINES = {
    "property": ("property",),
    "casualty": ("general_liability", "commercial_auto", "workers_compensation", "excess"),
}
REQUEST_KEYS = {
    "contract",
    "reference",
    "agent",
    "lines",
    "sectors",
    "subject",
    "annual_revenue_usd",
    "locations",
    "large_casualty",
    "observations",
}
CITATION_KEYS = {"code", "document", "page", "quote", "subject", "basis"}
# These additional fields are issued by the host, never taken from a model.
PROOF_KEYS = {"origin", "evidence", "stale"}


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _subject(value: object) -> bool:
    return (
        isinstance(value, dict)
        and set(value) == {"entity", "site", "period"}
        and all(_text(x) for x in value.values())
    )


def validate_citation(record: dict, *, checked: bool) -> None:
    keys = CITATION_KEYS | PROOF_KEYS if checked else CITATION_KEYS
    if not isinstance(record, dict) or set(record) != keys:
        raise ValueError("Unexpected or missing citation fields")
    if not _text(record["code"]) or record["code"] not in methods.TOPIC_BY_CODE:
        raise ValueError("Unknown observation code")
    if not _text(record["document"]) or not re.fullmatch(r"D[1-9][0-9]*", record["document"]):
        raise ValueError("Use a document reference issued for this run")
    if type(record["page"]) is not int or record["page"] < 1 or not _text(record["quote"]):
        raise ValueError("A citation requires a positive page and the exact words")
    if record["subject"] is not None and not _subject(record["subject"]):
        raise ValueError("Supply the citation entity, site and period or null")
    if record["basis"] is not None and not _text(record["basis"]):
        raise ValueError("Supply the comparison basis or null")
    if checked and (
        record["evidence"] not in ("verified", "not_found", "unevidenced")
        or type(record["stale"]) is not bool
        or not _text(record["origin"])
    ):
        raise ValueError("Invalid evidence status, freshness or origin")


def _scope(request: dict) -> tuple[dict, list[str]]:
    if not isinstance(request, dict) or not request.keys() <= REQUEST_KEYS:
        raise ValueError("Unexpected investigation fields")
    if request.get("contract") != CONTRACT or not _text(request.get("reference")):
        raise ValueError("Expected current contract and submission reference")
    if not _subject(request.get("subject")):
        raise ValueError("Identify one entity, site and period")
    agent = request.get("agent")
    if not _text(agent) or agent not in DISCIPLINES:
        raise ValueError("Expected a property or casualty agent")
    lines = request.get("lines")
    if not isinstance(lines, list) or any(line not in catalog.LINES for line in lines):
        raise ValueError("Invalid submission lines")
    assigned = [line for line in DISCIPLINES[agent] if line in lines]
    if not assigned:
        raise ValueError("No requested lines assigned to this agent")
    return catalog.plan(
        sectors=request.get("sectors"),
        lines=assigned,
        annual_revenue_usd=request.get("annual_revenue_usd"),
        locations=request.get("locations"),
        large_casualty=request.get("large_casualty", False),
    ), assigned


def lookup(request: dict, criterion_id: str) -> dict:
    """Read evidence guidance on demand, bounded to this agent's lines and operations."""
    plan, _ = _scope(request)
    for row in plan["rows"]:
        if row["id"] == criterion_id and row["boundary"] in ("compare", "partial"):
            return row
    raise ValueError("Check is outside this agent's investigation scope")


def _group(request: dict) -> tuple[dict, list]:
    observations = request.get("observations", [])
    if not isinstance(observations, list):
        raise TypeError("Expected a list of checked observations")
    groups = defaultdict(list)
    held = []
    origins = {}
    for record in observations:
        validate_citation(record, checked=True)
        doc = record["document"]
        origin = record["origin"].strip().casefold()
        if origins.setdefault(doc, origin) != origin:
            raise ValueError("A run document must keep one original source identity")
        topic = methods.TOPIC_BY_CODE[record["code"]]
        if topic != "placement":
            allowed = ("shuttle",) if request["agent"] == "casualty" else ("roof", "water")
            if topic not in allowed or "hotels" not in request["sectors"]:
                raise ValueError("Hotel observation outside the assigned operations or lines")
        reason = None
        if record["stale"]:
            reason = "recheck"
        elif record["evidence"] != "verified":
            reason = "source_check_needed"
        elif record["subject"] != request["subject"] or record["basis"] is None:
            reason = "scope_check_needed"
        if reason:
            held.append({"topic": topic, "document": doc, "page": record["page"], "state": reason})
        elif record not in groups[topic]:
            groups[topic].append(record)
    # A topic can cover several different roofs, service contracts or layers.
    # Never use input order to choose which of those interests a comparison means.
    for topic, records in list(groups.items()):
        if len({r["basis"] for r in records}) > 1:
            held.extend(
                {
                    "topic": topic,
                    "document": r["document"],
                    "page": r["page"],
                    "state": "basis_check_needed",
                }
                for r in records
            )
            del groups[topic]
    return groups, held


def investigate(request: dict) -> dict:
    """Consume a full, host-checked snapshot, not a partial update or a model's self-assessment."""
    plan, assigned = _scope(request)
    return _evaluate(request, plan, assigned)


def _evaluate(request: dict, plan: dict, assigned: list[str]) -> dict:
    """Evaluate once against the same scoped catalog used for initial screening."""
    rows = {row["id"]: row for row in plan["rows"]}
    groups, held = _group(request)
    issues = []
    touched = set()
    for topic in methods.TOPICS:
        records = groups.get(topic, [])
        if not records:
            continue
        if topic == "shuttle" and all(r["code"] == "no_owned_vehicles" for r in records):
            # An empty owned schedule by itself says nothing about a shuttle.
            continue
        if topic == "placement":
            result = methods.placement(records, "hotels" in request["sectors"])
        else:
            result = methods.HOTEL_METHODS[topic](records)
        checks = [
            {
                "id": key,
                "line": rows[key]["line"],
                "depth": rows[key]["depth"],
                "state": "linked_for_review",
                "investigate": task,
            }
            for key, task in result.checks.items()
            if key in rows
        ]
        if not checks:
            raise ValueError("The method does not match a catalog check for this run")
        touched.update(c["id"] for c in checks)
        state = result.state
        reason = result.reason
        owner, ask = result.owner, result.ask
        # A changed or unresolved side may overturn apparent agreement. Only
        # current, matched records can ever participate in a comparison.
        if state in ("documented", "corroborated") and any(h["topic"] == topic for h in held):
            state = "recheck"
            reason = "Resolve excluded or changed records before relying on this comparison."
            owner, ask = "Underwriter", "Which records still apply to this subject and period?"
        issues.append(
            {
                "topic": topic,
                "basis": records[0]["basis"],
                "state": state,
                "reason": reason,
                "owner": owner,
                "question": ask,
                "checks": checks,
                "citations": [
                    {k: r[k] for k in ("code", "document", "page", "quote")} for r in records
                ],
            }
        )
    # The order prioritizes investigation work only. No disposition or risk grade is emitted.
    order = ("discrepancy_for_review", "recheck", "open_question", "documented", "corroborated")
    issues.sort(key=lambda item: order.index(item["state"]))
    first = next((i for i in issues if i["question"]), None)
    if held and (first is None or first["state"] != "discrepancy_for_review"):
        h = held[0]
        followup = {
            "topic": h["topic"],
            "owner": "Underwriter",
            "question": f"Can the source and scope of {h['document']} page {h['page']} be confirmed for this review?",
        }
    elif first:
        followup = {key: first[key] for key in ("topic", "owner", "question")}
    else:
        followup = None
    unreviewed = [
        {k: r[k] for k in ("id", "line", "title", "depth")}
        for r in rows.values()
        if r["focus"] and r["id"] not in touched
    ]
    return {
        "contract": CONTRACT,
        "engine_version": ENGINE_VERSION,
        "catalog": {"version": catalog.VERSION, "sha256": catalog.SHA256},
        "reference": request["reference"],
        "subject": dict(request["subject"]),
        "agent": request["agent"],
        "lines": assigned,
        "sectors": list(dict.fromkeys(request["sectors"])),
        "segment": plan["segment"],
        "portfolio": plan["portfolio"],
        "large_casualty": request.get("large_casualty", False),
        "next_question": followup,
        "issues": issues,
        "held": held,
        "unreviewed_starting_checks": unreviewed,
        "candidate_count": len(rows),
    }

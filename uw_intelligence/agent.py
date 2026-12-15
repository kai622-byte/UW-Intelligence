"""Read-only actions for an admitted retail review. Recompute from the full current file."""

from . import engine
from .pricing import review_pricing
from .screening import screen

CONTRACT = "admitted-retail.agent.v1"
_CLOSED = {"documented", "corroborated"}
_PRIORITIES = ("verify", "urgent", "high", "normal", "limited", "monitor")
_IMPACTS = ("eligibility", "pricing", "terms", "authority")
_COMMON = {
    "impact": (*_IMPACTS, "limited", "unknown"),
    "search": ("pending", "exhausted"),
    "extension": ("inadequate_explanation", "recurring", "shared_control"),
}
_SAMPLE = {
    "severity": ("high", "ordinary"),
    "variation": ("high", "low"),
    "controls": ("weak", "reliable"),
    "common_practice": ("verified", "different"),
}
_PLACEMENT = {
    "incumbent": ("established_in_line", "specialist_on_account", "unknown"),
    "broker": ("firsthand", "indirect", "unknown"),
    "market": ("withdrawal_reported", "unknown"),
}
# Each extension stays within the requested discipline and the confirmed operations.
_RELATED = {
    "shuttle": ("H085", "H086", "H087", "H090", "H046", "H045", "H128"),
    "roof": ("H015", "H017", "H022", "H121"),
    "placement": ("H009", "H108", "BASE-B09"),
}
_WIDER = {
    "shuttle": ("H003", "H049", "H052", "H095", "H108"),
    "roof": ("H010", "H012", "H018", "H025", "H118"),
    "placement": ("H002", "H003", "H123", "BASE-B09"),
}


def _assessments(context, review):
    """Host judgments can direct attention. Only engine evidence can change a finding."""
    if context is None:
        return {}
    if (
        not isinstance(context, dict)
        or set(context) != {"subject", "reference", "topics"}
        or context["reference"] != review["reference"]
        or context["subject"] != review["subject"]
        or not isinstance(context["topics"], dict)
    ):
        raise ValueError("Match the assessment to the reference, site, entity and review period")
    issues = {i["topic"]: i for i in review["issues"]}
    for topic, item in context["topics"].items():
        issue = issues.get(topic)
        if (
            not issue
            or not isinstance(item, dict)
            or item.get("basis") != issue["basis"]
            or not engine._text(item.get("reason"))
        ):
            raise ValueError("Each assessment needs a matching topic, basis and documented reason")
        options = _COMMON | (_PLACEMENT if topic == "placement" else _SAMPLE)
        allowed = options.keys() | {"basis", "reason"}
        if topic == "placement" and item.get("incumbent") in (
            "established_in_line",
            "specialist_on_account",
        ):
            allowed |= {"line", "source", "period"}
            if item.get("line") not in review["lines"] or not all(
                engine._text(item.get(k)) for k in ("source", "period")
            ):
                raise ValueError("Incumbent experience needs an assigned line, source and period")
        if item.get("extension") is not None:
            if issue["state"] != "discrepancy_for_review" or not engine._text(
                item.get("connection")
            ):
                raise ValueError(
                    "Extending review requires a discrepancy and a specific connection"
                )
            allowed.add("connection")
        if not item.keys() <= allowed or any(
            item[k] not in options[k] for k in item.keys() & options.keys()
        ):
            raise ValueError("Unexpected assessment fields or values")
    return {topic: item.copy() for topic, item in context["topics"].items()}


def _sampling(item, locations):
    """Sampling is a separate task. Never expand the scope of an established fact."""
    high = item.get("severity") == "high"
    varied = item.get("variation") == "high"
    weak = item.get("controls") == "weak"
    common = item.get("common_practice")
    multiple = locations != 1
    if weak or varied or high or (multiple and common == "different"):
        return "expand_sample", (
            "Verify common procedures and separate differing operations. Test peak periods. "
            "Check local controls and expand the sample if exceptions recur."
        )
    if multiple and (not locations or common != "verified"):
        return "verify_sites", (
            "Check which sites share the agreement, practices and backup controls. "
            "Sample exceptions before relying on a portfolio conclusion."
        )
    if all(k in item for k in ("severity", "variation", "controls")):
        return "stop_sampling", (
            "Record the reviewed scope and remaining uncertainty. Reopen on new exceptions."
        )
    return "assess_sample", (
        "Check severity, variation and control reliability before extending the time period."
    )


def _investigation_task(issue, item):
    """Select the first useful record, reserving external questions for human review."""
    topic = issue["topic"]
    state = issue["state"]
    codes = {c["code"] for c in issue["citations"]}
    priority = "normal"
    why = [issue["reason"]]
    task = {
        "shuttle": "Compare the transport contract, trip assignments and overflow records.",
        "roof": "Reconcile the dated roof plan, survey and closeouts by section.",
        "water": "Match incident dates to work orders, claims, retained losses and repeat repairs.",
        "placement": "Check the incumbent's dated notice or terms and the unmet client need.",
    }[topic]
    if state == "discrepancy_for_review":
        priority = "urgent"
        task += " Seek a documented explanation and check related representations."
    elif item.get("impact") in _IMPACTS:
        priority = "high"
    elif item.get("impact") == "limited":
        priority = "limited"
    if topic == "placement" and "reported_exit" in codes and "renewal_offer" not in codes:
        if item.get("incumbent") in ("established_in_line", "specialist_on_account"):
            priority = "urgent"
            why.append("Relevant incumbent experience warrants prompt independent verification.")
            task += " Look for inspection findings, outstanding recommendations and loss history."
        if item.get("broker") == "indirect":
            task += " Trace the producer's report to the original correspondence."
        if item.get("market") == "withdrawal_reported":
            task += " Confirm whether the reported market withdrawal applies to this policy."
    if item.get("impact") in _IMPACTS:
        why.append(f"Potential effect on {item['impact']}.")
    if item:
        why.append(item["reason"])
    if item.get("extension"):
        why.append(item["connection"])
        task += " Check the other records affected by the documented connection."
    # A single question serves all linked lines. The software never contacts a broker.
    if item.get("search") == "exhausted":
        if item.get("impact") in _IMPACTS:
            return "review_request", priority, task, why
        if priority == "limited":
            return "monitor", "monitor", "Retain the gap and revisit if the facts change.", why
        return "assess_impact", priority, "Identify which underwriting decision could change.", why
    return "verify_records", priority, task, why


def _actions(review, rows, topics, locations):
    actions = []
    by_topic = {i["topic"]: i for i in review["issues"]}
    held_topics = {h["topic"] for h in review["held"]}
    for topic in sorted(held_topics):
        held = [h for h in review["held"] if h["topic"] == topic]
        actions.append(
            {
                "topic": topic,
                "kind": "recheck",
                "priority": "verify",
                "principles": [3, 5],
                "owner": "Underwriter",
                "checks": [],
                "sources": held,
                "instruction": "Verify source, freshness and matching scope before using held records.",
                "reasons": sorted({h["state"] for h in held}),
            }
        )
    for topic, issue in by_topic.items():
        if topic in held_topics:
            continue
        item = topics.get(topic, {})
        ids = [check["id"] for check in issue["checks"]]
        principles = [3]
        if topic == "placement":
            principles.append(6)
        if issue["state"] == "discrepancy_for_review":
            principles.append(4)
            ids.extend(_RELATED.get(topic, ()))
            if item.get("extension"):
                ids.extend(_WIDER.get(topic, ()))
        action = {
            "topic": topic,
            "basis": issue["basis"],
            "principles": principles,
            "owner": "Underwriter",
            "checks": [k for k in dict.fromkeys(ids) if k in rows],
            "sources": [{"document": c["document"], "page": c["page"]} for c in issue["citations"]],
        }
        if issue["state"] in _CLOSED:
            action.update(
                kind="stop",
                priority="monitor",
                reasons=[issue["reason"]],
                instruction="Close this question only for the documented scope.",
            )
            principles.append(5)
            if topic != "placement":
                kind, task = _sampling(item, locations)
                actions.append(
                    {
                        **action,
                        "kind": kind,
                        "instruction": task,
                        "priority": {"expand_sample": "high", "stop_sampling": "monitor"}.get(
                            kind, "normal"
                        ),
                        "reasons": [item.get("reason", "Representativeness is unverified.")],
                    }
                )
        else:
            kind, priority, task, why = _investigation_task(issue, item)
            if topic == "placement" and {"roof", "water"} & by_topic.keys():
                task += (
                    " Compare the timing of the exit with inspections and repairs. Verify any link."
                )
            action.update(kind=kind, priority=priority, instruction=task, reasons=why)
            if issue["state"] == "discrepancy_for_review":
                action["extension"] = item.get("extension", "related_only")
            if kind == "review_request":
                action["draft"] = {"for": issue["owner"], "question": issue["question"]}
        actions.append(action)
        if topic == "shuttle" and "H085" in rows:
            actions.append(
                {
                    "owner": "Underwriter",
                    "sources": action["sources"],
                    "topic": "business_driving",
                    "principles": [3, 4] if 4 in principles else [3],
                    "kind": "measure_exposure",
                    "checks": ["H085", "H086"],
                    "priority": "high"
                    if any(c["code"] == "employee_trip" for c in issue["citations"])
                    else "normal",
                    "instruction": (
                        "Reconcile employee trips, reimbursed and unreimbursed miles, vehicle owner, "
                        "rental days and costs. Keep contracted transport separate."
                    ),
                    "reasons": [
                        "The shuttle finding leaves other hired and non-owned use unmeasured."
                    ],
                }
            )
    return actions


def _screening(rows, review, snapshot, pages):
    # A held record, even one submitted twice, cannot become a lead by another route.
    held_docs = {h["document"] for h in review["held"]}
    checked = [
        {k: citation[k] for k in ("document", "page", "quote")}
        for citation in snapshot.get("observations", [])
        if citation["document"] not in held_docs
    ]
    leads = screen(list(rows.values()), pages)
    checked_leads = screen(list(rows.values()), checked)
    linked = {c["id"] for i in review["issues"] for c in i["checks"]}
    result = []
    for key, row in rows.items():
        pending = [lead for lead in leads[key] if lead["document"] not in held_docs]
        state = "linked" if key in linked else "unreviewed"
        if pending or (checked_leads[key] and key not in linked):
            state = "review_lead"
        result.append(
            {
                "id": key,
                "line": row["line"],
                "title": row["title"],
                "boundary": row["boundary"],
                "state": state,
                "leads": pending
                + [p for p in checked_leads[key] if p not in pending and key not in linked],
                "first": row["first"],
                "other": row["other"],
            }
        )
    return result


def _lead_actions(screening):
    # One read per page, even when several assigned lines share an exposure.
    pages = {}
    for check in screening:
        if check["state"] != "review_lead":
            continue
        for lead in check["leads"]:
            key = (lead["document"], lead["page"])
            pages.setdefault(key, []).append(check["id"])
    return [
        {
            "kind": "review_lead",
            "topic": "screening",
            "priority": "high",
            "principles": [3],
            "checks": ids,
            "sources": [{"document": doc, "page": page}],
            "owner": "Underwriter",
            "instruction": f"Review {doc} page {page} for {', '.join(ids)}. Confirm meaning, scope and source.",
            "reasons": [
                "Text match only. Verify before adding observations or contacting the broker."
            ],
        }
        for (doc, page), ids in pages.items()
    ]


def _pricing(pricing, review, actions, rows):
    if pricing is None:
        return None
    if (
        not isinstance(pricing, dict)
        or pricing.get("reference") != review["reference"]
        or pricing.get("subject") != review["subject"]
        or pricing.get("line") not in review["lines"]
    ):
        raise ValueError("Match pricing to this submission, reviewed subject and assigned line")
    blockers = []
    if not any(
        check["line"] == pricing["line"] for issue in review["issues"] for check in issue["checks"]
    ):
        blockers.append("No reviewed exposure evidence for this line.")
    for action in actions:
        if action["kind"] in {"stop", "stop_sampling", "monitor"}:
            continue
        if action["checks"] and not any(
            rows[key]["line"] in (None, pricing["line"]) for key in action["checks"]
        ):
            continue
        if (
            action["topic"] == "placement"
            and action["kind"] != "recheck"
            and not action.get("extension")
        ):
            # Identity and market availability by themselves cannot change a risk estimate.
            continue
        if action["priority"] == "limited":
            continue
        blockers.append(f"{action['topic']} · {action['instruction']}")
    return review_pricing(pricing, blockers=list(dict.fromkeys(blockers)))


def run_agent(request: dict, *, context=None, pricing=None) -> dict:
    """Evaluate an approved snapshot plus optional unclassified page leads.

    Host-supplied assessments may govern effort and draft questions. They cannot
    override held evidence, grant authority, or make a statement a verified fact.
    """
    if not isinstance(request, dict):
        raise TypeError("Expected an investigation snapshot")
    snapshot = request.copy()
    pages = snapshot.pop("pages", [])
    plan, assigned = engine._scope(snapshot)
    review = engine._evaluate(snapshot, plan, assigned)
    rows = {row["id"]: row for row in plan["rows"]}
    topics = _assessments(context, review)
    screening = _screening(rows, review, snapshot, pages)
    actions = _actions(review, rows, topics, snapshot.get("locations"))
    leads = _lead_actions(screening)
    pending_checks = {key for action in leads for key in action["checks"]}
    for action in actions:
        if set(action["checks"]) & pending_checks and action["kind"] in (
            "review_request",
            "stop",
            "stop_sampling",
            "monitor",
        ):
            action.pop("draft", None)
            action.update(
                kind="reassess",
                priority="normal",
                instruction="Resolve new page leads before closing or requesting evidence.",
            )
    actions.extend(leads)
    if not actions:
        starting = [r["id"] for r in review["unreviewed_starting_checks"]]
        actions.append(
            {
                "topic": "screening",
                "kind": "collect_evidence",
                "priority": "normal",
                "principles": [3],
                "owner": "Underwriter",
                "checks": starting,
                "sources": [],
                "instruction": "Open the submission and check the initial sources for each assigned line.",
                "reasons": ["The available text did not establish an exposure finding."],
            }
        )
    actions.sort(key=lambda action: _PRIORITIES.index(action["priority"]))
    return {
        "contract": CONTRACT,
        "investigation": review,
        "assessments": topics,
        "screening": screening,
        "actions": actions,
        "pricing": _pricing(pricing, review, actions, rows),
    }

"""Optional in-process adapter for a permission-checked Workbench ToolContext.

This is a host-side dry run. It does not register a tool, change the Workbench
definition, write a finding, or expose the review to a model.
"""

from .engine import CONTRACT, investigate, validate_citation


def review_run(
    ctx,
    *,
    sectors,
    subject,
    citations,
    annual_revenue_usd=None,
    locations=None,
    large_casualty=False,
    source_families=None,
    with_actions=False,
    context=None,
):
    """Review human-tagged citations, optionally screening other run-local text for leads.

    Accept no caller-supplied verification verdicts, tenant IDs or requested lines.
    The host can group separate documents that copy the same original via
    source_families, a mapping from run-local document references to shared keys.
    """
    from app.agent import checks, kinds
    from app.agent.tools.base import Refused
    from app.auth.permissions import Permission
    from app.enums import AgentRunStatus
    from app.models import AgentRun, Document

    if not isinstance(citations, list):
        raise TypeError("Expected a list of reviewed citations")
    if source_families is not None and not isinstance(source_families, dict):
        raise TypeError("Expected a source family mapping")
    if type(with_actions) is not bool or (context is not None and not with_actions):
        raise ValueError("Enable with_actions to supply host assessments")
    ctx.user(Permission.AGENT_RUN)
    submission = ctx.submission(ctx.user(Permission.SUBMISSION_READ))
    run = ctx.db.get(AgentRun, ctx.run_id)
    if (
        run is None
        or run.organisation_id != ctx.organisation_id
        or run.submission_id != submission.id
        or run.requested_by_user_id != ctx.user_id
        or run.agent != ctx.agent
        or run.skill_version_id != ctx.skill_version_id
        or run.status != AgentRunStatus.WORKING
    ):
        raise Refused("The run is not active for this submission, agent and user")
    assigned = kinds.lines_for(ctx.agent, submission.lines)
    if not assigned:
        raise Refused("This submission has no lines for this agent")
    # A SHA identifies exact copies. A host-provided family can only combine
    # origins, never turn two copies of the same original into distinct evidence.
    refs = {}
    origins = {}
    by_family = {}
    pending = dict(ctx.ledger.pages) if with_actions else {}
    for citation in citations:
        validate_citation(citation, checked=False)
    documents = dict.fromkeys(c["document"] for c in citations)
    documents.update(dict.fromkeys(ref for ref, _ in pending))
    for ref in documents:
        served = ctx.ledger.get(ref)
        if served is None or served.kind != "document":
            refs[ref] = "unavailable"
            continue
        if served.record_id is None:
            origin = "email"
        else:
            doc = ctx.db.get(Document, served.record_id)
            if (
                doc is None
                or doc.organisation_id != ctx.organisation_id
                or doc.submission_id != submission.id
                or not doc.sha256
            ):
                raise Refused("Document unavailable for this submission")
            origin = doc.sha256
        family = (source_families or {}).get(ref)
        if family is not None:
            if not isinstance(family, str) or not family.strip():
                raise ValueError("Use a nonempty original-source family")
            family = family.strip().casefold()
        refs[ref] = origin
        origins[origin] = origin
        if family is not None:
            by_family.setdefault(family, set()).add(origin)
    for group in by_family.values():
        members = {origins[k] for k in group}
        root = min(members)
        origins = {k: root if v in members else v for k, v in origins.items()}

    observations = []
    for c in citations:
        given = {k: c[k] for k in ("document", "page", "quote")}
        side = checks.check_side(ctx.db, ctx.organisation_id, ctx.ledger, given)
        origin = refs[c["document"]]
        page = (c["document"], c["page"])
        if page in pending and str(side.evidence) == "verified":
            # Screen the remaining text. Never promote it to a verified observation.
            pending[page] = pending[page].replace(c["quote"], "\n")
        observations.append(
            {
                **c,
                "origin": origins.get(origin, origin),
                "evidence": str(side.evidence) if origin != "unavailable" else "not_found",
                "stale": bool(side.source.get("changed_since_read")),
            }
        )
    snapshot = {
        "contract": CONTRACT,
        "reference": submission.reference,
        "agent": str(ctx.agent),
        "lines": [str(line) for line in assigned],
        "subject": subject,
        "sectors": sectors,
        "annual_revenue_usd": annual_revenue_usd,
        "locations": locations,
        "large_casualty": large_casualty,
        "observations": observations,
    }
    if not with_actions:
        return investigate(snapshot)

    from .agent import run_agent

    snapshot["pages"] = [
        {"document": ref, "page": page, "quote": text}
        for (ref, page), text in pending.items()
        if refs[ref] != "unavailable" and text and text.strip()
    ]
    return run_agent(snapshot, context=context)

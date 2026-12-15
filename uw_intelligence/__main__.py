"""Replay a de-identified investigation snapshot or retrieve one applicable check."""

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

from .agent import run_agent
from .engine import investigate, lookup
from .pricing import review_pricing


def _load(path):
    data = json.loads(sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("Each input file must contain a JSON object")
    return data


def _dollars(value):
    if value is None:
        return "unknown"
    amount = Decimal(value)
    return f"{'-' if amount < 0 else ''}${abs(amount):,.2f}"


def pricing_brief(result):
    lines = [
        f"{result['reference']} · {result['line']} · {result['terms_version']}",
        f"Pricing review · {result['state'].replace('_', ' ')}",
        (
            f"Proposal {_dollars(result['premium'])} · target {_dollars(result['technical_target'])}"
            f" · floor {_dollars(result['economic_floor'])}"
        ),
        f"Expected underwriting result {_dollars(result['expected_result'])}",
        *result["reasons"],
    ]
    if result.get("economic_rationale"):
        lines.append(f"Commercial rationale · {result['economic_rationale']}")
    if plan := result["improvement"]:
        lines.extend(
            [
                f"Term sensitivity {_dollars(plan['sensitivity'])} · supported benefit {_dollars(plan['credit'])}",
                plan["reason"],
            ]
        )
    return "\n".join(lines)


def agent_brief(result):
    review = result["investigation"]
    subject = review["subject"]
    lines = [
        f"{review['reference']} · {review['agent'].title()} · {subject['site']} · {subject['period']}",
        (
            f"{len(result['screening'])} scoped checks · "
            f"{len(review['unreviewed_starting_checks'])} starting checks still unreviewed"
        ),
    ]
    for task in result["actions"]:
        sources = ", ".join(
            dict.fromkeys(f"{s['document']} p. {s['page']}" for s in task["sources"])
        )
        lines.extend(
            [
                "",
                (
                    f"{task['topic'].replace('_', ' ').title()} · {task['kind'].replace('_', ' ')} · "
                    f"{task['priority']} · {task['owner']}"
                ),
                task["instruction"],
                *task["reasons"],
                " · ".join(s for s in (sources, ", ".join(task["checks"])) if s),
            ]
        )
        if draft := task.get("draft"):
            lines.append(f"Draft for {draft['for']} · {draft['question']}")
    if result["pricing"]:
        lines.extend(["", pricing_brief(result["pricing"])])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="JSON snapshot, or - for standard input")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", help="Retrieve one in-scope method by catalog ID")
    mode.add_argument("--agent", action="store_true", help="Plan read-only investigation actions")
    parser.add_argument("--context", help="Scoped host assessments for --agent")
    parser.add_argument("--pricing", help="Review one pricing option alone or with --agent")
    parser.add_argument("--brief", action="store_true", help="Print a short human review")
    args = parser.parse_args()
    try:
        if [args.file, args.context, args.pricing].count("-") > 1:
            parser.error("Standard input can supply only one file")
        if args.context and not args.agent:
            parser.error("--context requires --agent")
        if args.pricing and not args.agent:
            if args.file or args.check:
                parser.error("Use --agent to include investigation results in pricing review")
            result = review_pricing(_load(args.pricing), blockers=[])
            print(pricing_brief(result) if args.brief else json.dumps(result, indent=2))
            return
        if not args.file:
            parser.error("Supply an investigation snapshot")
        request = _load(args.file)
        if args.agent:
            result = run_agent(
                request,
                context=_load(args.context) if args.context else None,
                pricing=_load(args.pricing) if args.pricing else None,
            )
            print(
                agent_brief(result)
                if args.brief
                else json.dumps(result, ensure_ascii=False, indent=2)
            )
            return
        if args.check and args.brief:
            parser.error("Choose either --check or --brief")
        output = lookup(request, args.check) if args.check else investigate(request)
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    if not args.brief:
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return
    print(
        f"{output['reference']} · {output['agent'].title()} · {output['subject']['site']} · {output['subject']['period']}"
    )
    print(
        f"Account segment {output['segment']} · {len(output['unreviewed_starting_checks'])} starting checks untouched"
    )
    if next_item := output["next_question"]:
        print(f"\nAsk {next_item['owner']}\n{next_item['question']}")
    for held in output["held"]:
        print(f"\n{held['document']} p. {held['page']} · {held['state'].replace('_', ' ')}")
    for issue in output["issues"]:
        print(f"\n{issue['topic'].title()} · {issue['state'].replace('_', ' ')}\n{issue['reason']}")
        for citation in issue["citations"]:
            print(f"  {citation['document']} p. {citation['page']} · {citation['quote']}")
        for check in issue["checks"]:
            print(f"  {check['id']} · {check['line'] or 'account'} · {check['investigate']}")
        if issue["question"] and issue["question"] != next_item["question"]:
            print(f"  Ask {issue['owner']} · {issue['question']}")


if __name__ == "__main__":
    main()

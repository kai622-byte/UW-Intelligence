"""Replay a de-identified investigation snapshot or retrieve one applicable check."""

import argparse
import json
import sys
from pathlib import Path

from .engine import investigate, lookup


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="JSON snapshot, or - for standard input")
    parser.add_argument("--check", help="Retrieve one in-scope method by catalog ID")
    parser.add_argument("--brief", action="store_true", help="Print a short human review")
    args = parser.parse_args()
    try:
        request = json.loads(
            sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        )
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

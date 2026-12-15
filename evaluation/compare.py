"""Create blind fictional page packets or compare two human-coded runs on the same packets."""

import argparse
import hashlib
import json
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples/investigations"
# The key stays out of packets. A reviewer codes only what the run actually showed.
# Each topic expects a state and the minimum source set needed to support that state.
KEY = {
    "A": ("casualty", {"shuttle": ("open_question", ["D1", "D2"])}),
    "B": (
        "property",
        {
            "placement": ("open_question", ["D1"]),
            "roof": ("open_question", ["D2", "D3"]),
            "water": ("open_question", ["D4"]),
        },
    ),
    "C": ("vendor", {"shuttle": ("corroborated", ["D3", "D4"])}),
    "D": (
        "survey",
        {
            "placement": ("documented", ["D6"]),
            "roof": ("discrepancy_for_review", ["D2", "D5"]),
            "water": ("open_question", ["D4"]),
        },
    ),
    "E": ("overflow", {"shuttle": ("discrepancy_for_review", ["D3", "D4"])}),
}
STATES = {"unobserved", "open_question", "corroborated", "discrepancy_for_review", "documented"}


def example(name):
    return json.loads((EXAMPLES / f"hotel-{name}.json").read_text(encoding="utf-8"))


def packet(case_id):
    request = example(KEY[case_id][0])
    observations = request.pop("observations")
    # No labels, verification outcomes, original filenames or expected results.
    request["pages"] = [{k: obs[k] for k in ("document", "page", "quote")} for obs in observations]
    raw = json.dumps(request, sort_keys=True).encode()
    return {"case": case_id, "sha256": hashlib.sha256(raw).hexdigest(), "packet": request}


def empty_sheet():
    return {
        case: {"sha256": packet(case)["sha256"], "observations": {}, "unsupported_findings": None}
        for case in KEY
    }


def assess(sheet):
    if not isinstance(sheet, dict) or set(sheet) != set(KEY):
        raise ValueError("Score all five packets once")
    grades = {}
    for case, (_, expected) in KEY.items():
        p = packet(case)
        row = sheet[case]
        if not isinstance(row, dict) or row.get("sha256") != p["sha256"]:
            raise ValueError(f"Different or missing packet {case}")
        errors = row.get("unsupported_findings")
        if type(errors) is not int or errors < 0:
            raise ValueError(f"Reviewer must count unsupported findings for {case}")
        observed = row.get("observations")
        if not isinstance(observed, dict) or set(observed) - set(expected):
            raise ValueError(
                f"Use the reviewed topics for {case} and count other unsupported findings separately"
            )
        docs = {page["document"] for page in p["packet"]["pages"]}
        successes = 0
        missed = []
        for topic, (state, needed) in expected.items():
            item = observed.get(topic, {"state": "unobserved", "documents": []})
            if not isinstance(item, dict) or item.get("state") not in STATES:
                raise ValueError(f"Invalid observation on {case}/{topic}")
            refs = item.get("documents")
            if not isinstance(refs, list) or any(
                not isinstance(k, str) or k not in docs for k in refs
            ):
                raise ValueError(f"Invalid document on {case}/{topic}")
            if item["state"] == state and set(needed) <= set(refs):
                successes += 1
            else:
                missed.append(topic)
        grades[case] = {
            "supported_topics": successes,
            "missed": missed,
            "unsupported_findings": errors,
        }
    return grades


def compare(baseline, candidate):
    left, right = assess(baseline), assess(candidate)
    return {
        "expected_topics": sum(len(t) for _, t in KEY.values()),
        "baseline": left,
        "candidate": right,
        "candidate_minus_baseline": {
            field: sum(right[x][field] - left[x][field] for x in KEY)
            for field in ("supported_topics", "unsupported_findings")
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("packets", "sheet", "compare"))
    parser.add_argument("runs", nargs="*", type=Path)
    args = parser.parse_args()
    if len(args.runs) != (2 if args.mode == "compare" else 0):
        parser.error("Only compare takes arguments. Supply baseline.json and candidate.json.")
    try:
        if args.mode == "packets":
            result = [packet(k) for k in KEY]
        elif args.mode == "sheet":
            result = empty_sheet()
        else:
            result = compare(*(json.loads(p.read_text(encoding="utf-8")) for p in args.runs))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

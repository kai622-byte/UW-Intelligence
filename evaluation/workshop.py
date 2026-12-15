"""Build an offline viewer for the actual agent outputs on the fictional workshop files."""

import json
from pathlib import Path

from uw_intelligence.agent import run_agent
from uw_intelligence.pricing import review_pricing

from .compare import example

ROOT = Path(__file__).resolve().parents[1]


def _load(group, name):
    return json.loads((ROOT / "examples" / group / f"{name}.json").read_text(encoding="utf-8"))


def _variant(label, snapshot, context=None, price=None):
    result = run_agent(snapshot, context=context, pricing=price)
    titles = {row["id"]: row["title"] for row in result["screening"]}
    return {
        "label": label,
        "pages": [
            {k: obs[k] for k in ("origin", "document", "quote")} for obs in snapshot["observations"]
        ],
        "actions": [
            task | {"titles": [titles[key] for key in task["checks"]]} for task in result["actions"]
        ],
        "scoped": len(titles),
        "pricing": result["pricing"],
        "findings": {i["topic"]: i["state"] for i in result["investigation"]["issues"]},
    }


def cases():
    first, conflict, vendor, initial, final = [
        example(key) for key in ("casualty", "overflow", "vendor", "property", "survey")
    ]
    exhausted = _load("assessments", "transport-request")
    wider = _load("assessments", "transport-request")
    wider["topics"]["shuttle"].update(
        extension="recurring",
        connection="Assume other shifts used the same dispatch procedure and recorded further exceptions.",
    )
    price = _load("pricing", "hotel-discretion")

    def option(label, **change):
        return {"label": label, "pricing": review_pricing(price | change, blockers=[])}

    return [
        (
            "Airport shuttle",
            [
                _variant("File review", first),
                _variant("Material gap after search", first, exhausted),
            ],
        ),
        (
            "Employee trip",
            [
                _variant("One exception", conflict),
                _variant("Repeated exceptions", conflict, wider),
            ],
        ),
        (
            "Vendor records",
            [
                _variant("November sample", vendor),
                _variant("Peak season varies", vendor, _load("assessments", "transport-sampling")),
            ],
        ),
        (
            "Incumbent exit",
            [
                _variant("Broker report", initial),
                _variant(
                    "Established incumbent", initial, _load("assessments", "established-incumbent")
                ),
            ],
        ),
        (
            "Roof and water",
            [
                _variant("Both records + promise", final, price=_load("pricing", "hotel-promise")),
                *[
                    _variant(
                        label,
                        final
                        | {"observations": [r for r in final["observations"] if r["code"] != omit]},
                    )
                    for label, omit in (
                        ("Notice only", "survey_partial"),
                        ("Survey only", "withdrawal_notice"),
                    )
                ],
            ],
        ),
        (
            "Pricing discretion",
            [
                option("Supported proposal"),
                option("Missing rationale", economic_rationale=None),
                option("Authority exceeded", within_authority=False),
                option(
                    "Below floor",
                    premium="107000.00",
                    other_costs="23540.00",
                    economic_rationale=None,
                    terms_version="Alternative at $107,000",
                    rating_support="Assume the rating plan independently supports this alternative.",
                ),
            ],
        ),
    ]


def build():
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    data = json.dumps(cases(), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("/* workshop */", data)


if __name__ == "__main__":
    out = ROOT / "dist" / "Agent-Workshop.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(out)

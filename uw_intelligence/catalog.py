"""Project the Phase 1 evidence library onto the requested Workbench lines.

These rows describe possible checks and reference sources. They do not establish
anything about a submission. Only confirmed annual revenue belongs in a plan.
"""

import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

_PATH = Path(__file__).with_name("knowledge.json")
if not _PATH.is_file():
    # The wheel includes the snapshot. In a checkout, read Phase 1 directly.
    _PATH = Path(__file__).resolve().parents[1] / "intelligence" / "phase1" / "knowledge.json"
_raw = _PATH.read_bytes()
SHA256 = hashlib.sha256(_raw).hexdigest()
_DATA = json.loads(_raw)
del _raw

VERSION = _DATA["version"]
SECTORS = ("hotels", *_DATA["sectors"])
LINES = tuple(_DATA["workbench_lines"])
_LINE_NAMES = {code: name for name, code in _DATA["workbench_lines"].items()} | {"B": None}
_RULES = _DATA["segment_rules"]
_HOTEL = _DATA["hotel_reference"]

# The hotel workbook predates the scope field. Keep the field guide's starting set.
_HOTEL_FOCUS = frozenset(
    [
        "H001",
        "H002",
        "H003",
        "H009",
        "H010",
        "H014",
        "H018",
        "H022",
        "H025",
        "H031",
        "H035",
        "H036",
        "H040",
        "H045",
        "H046",
        "H049",
        "H052",
        "H054",
        "H056",
        "H064",
        "H074",
        "H084",
        "H085",
        "H095",
        "H099",
        "H108",
        "H128",
    ]
)
_GUIDANCE = {
    "specialist": "Route this question to the relevant specialist.",
    "human": "Record the authorized reviewer and the basis for the decision.",
    "calculation": "Use a validated calculation with documented assumptions and review.",
}
_UNKNOWN_METHOD = (
    "Confirm the revenue period and operating entities. "
    "Address the material exposure without assigning a size band."
)


def _segment(amount: str | None) -> str:
    if amount is None:
        return "unknown"
    # Workbench serializes Numeric(16, 2) as plain decimal text.
    if not isinstance(amount, str) or not re.fullmatch(r"[0-9]{1,14}(?:\.[0-9]{1,2})?", amount):
        raise ValueError("annual_revenue_usd must be nonnegative decimal USD text or null")
    value = Decimal(amount)
    if value < _RULES["small_below_usd"]:
        return "small"
    return "middle" if value <= _RULES["middle_through_usd"] else "large"


def _sources(directory: dict, keys: list[str]) -> list[dict]:
    sources = []
    for key in keys:
        entry = directory[key]
        url = entry["url"] or ""
        limit = entry.get("limit") or f"{entry['use']} {entry['limitations']}"
        sources.append(
            {
                "title": entry["title"],
                "url": url if url.startswith("https://") else "",
                "limit": limit,
            }
        )
    return sources


def _hotel_row(record: dict, depth: str) -> dict:
    # Unknown size can still use the basic evidence, without assuming a small account.
    tier = record["small" if depth == "unknown" else depth]
    guidance = _GUIDANCE.get(record["boundary"], "")
    return {
        "id": record["id"],
        "line": _LINE_NAMES[record["line"]],
        "sector": "hotels",
        "boundary": record["boundary"],
        "title": record["decision"],
        "focus": record["id"] in _HOTEL_FOCUS,
        "depth": depth,
        "first": tier["evidence"],
        "other": tier["verification"],
        "question": record["decision"],
        "method": _UNKNOWN_METHOD if depth == "unknown" else tier["firstAction"],
        "action": f"{tier['uncertainty']} {guidance}".strip(),
        "owner": _DATA["patterns"]["hotels"][record["line"]]["owner"],
        "sources": _sources(_HOTEL["sources"], tier["refs"]),
    }


def _row(record: dict, depth: str, operations: list[str]) -> dict:
    owners = dict.fromkeys(_DATA["patterns"][s][record["line"]]["owner"] for s in operations)
    return {
        "id": record["id"],
        "line": _LINE_NAMES[record["line"]],
        "sector": record["sector"],
        "boundary": "compare",
        "title": record["title"],
        "focus": record["scope"] != "If exposed",
        "depth": depth,
        "first": record["first"],
        "other": record["other"],
        "question": record["question"],
        "method": _UNKNOWN_METHOD if depth == "unknown" else record[depth],
        "action": record["action"],
        "owner": record.get("case", {}).get("owner") or " / ".join(owners),
        "sources": _sources(_DATA["sources"], record["sources"]),
    }


def plan(
    *,
    sectors: list[str],
    lines: list[str],
    annual_revenue_usd: str | None = None,
    locations: int | None = None,
    large_casualty: bool = False,
) -> dict:
    """Select checks once in library order. Account-wide checks have line=None."""
    if not isinstance(sectors, list) or not sectors or any(s not in SECTORS for s in sectors):
        raise ValueError("sectors must be a nonempty list of known operations")
    if not isinstance(lines, list) or not lines or any(line not in LINES for line in lines):
        raise ValueError("lines must be a nonempty list of Workbench line names")
    if locations is not None and (type(locations) is not int or not 0 <= locations < 2**53):
        raise ValueError("locations must be a nonnegative JSON-safe integer or null")
    if type(large_casualty) is not bool:
        raise ValueError("large_casualty must be a boolean")

    segment = _segment(annual_revenue_usd)
    portfolio = None if locations is None else locations > _RULES["portfolio_more_than_locations"]
    requested = {"B"} | {_DATA["workbench_lines"][line] for line in lines}
    casualty = _RULES["large_casualty_lines"] if large_casualty else ()
    depths = {code: "large" if portfolio or code in casualty else segment for code in requested}
    rows = []
    if "hotels" in sectors:
        for record in _HOTEL["decisions"]:
            if record["line"] in requested and record["boundary"] != "out-of-scope":
                rows.append(_hotel_row(record, depths[record["line"]]))

    operations = [sector for sector in SECTORS if sector in sectors]
    other = [sector for sector in operations if sector != "hotels"]
    # The hotel workbook includes its own account checks. Other industries share
    # one foundation, and all seven operations share the large-program checks.
    groups = {sector: [sector] for sector in other}
    groups["complex"] = operations
    if other:
        groups["common"] = other
    for group, applicable in groups.items():
        for record in _DATA["criteria"]:
            if record["sector"] != group or record["line"] not in requested:
                continue
            depth = depths[record["line"]]
            if group != "complex" or depth == "large":
                rows.append(_row(record, depth, applicable))
    return {"version": VERSION, "segment": segment, "portfolio": portfolio, "rows": rows}

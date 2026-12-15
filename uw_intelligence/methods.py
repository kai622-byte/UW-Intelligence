"""Narrow, explainable investigation methods for a single site and period.

Codes describe reviewed excerpts. The code never classifies free text or decides
coverage. Each issue concerns one question, even when several lines need the answer.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    state: str
    reason: str
    owner: str | None
    ask: str | None
    checks: dict[str, str]


def independent(left: dict, right: dict) -> bool:
    # A different page, an extracted copy, or the same quoted words are weak support.
    return (
        left["document"] != right["document"]
        and left["origin"].strip().casefold() != right["origin"].strip().casefold()
        and " ".join(left["quote"].casefold().split())
        != " ".join(right["quote"].casefold().split())
    )


def paired(records: list[dict], left: str, right: str) -> bool:
    return any(
        independent(a, b)
        for a in records
        if a["code"] == left
        for b in records
        if b["code"] == right
    )


def placement(records: list[dict], hotel: bool) -> Question:
    checks = {
        "H009" if hotel else "BASE-B09": "Establish the incumbent position on the requested terms."
    }
    codes = {r["code"] for r in records}
    notice = "withdrawal_notice" in codes
    offer = "renewal_offer" in codes
    if notice and offer:
        return Question(
            "discrepancy_for_review"
            if paired(records, "withdrawal_notice", "renewal_offer")
            else "open_question",
            "Both a withdrawal and an offer appear in the file. Check versions, dates and participation.",
            "Retail producer",
            "Which written position is current for the requested coverage?",
            checks,
        )
    if offer:
        return Question(
            "open_question",
            "There is a renewal offer. The client's unmet need is unclear.",
            "Retail producer",
            "Which requirement does the current renewal offer fail to meet?",
            checks,
        )
    if notice:
        return Question(
            "documented",
            "A matching withdrawal notice establishes the replacement need. "
            "It establishes no change in the insured's operations.",
            None,
            None,
            checks,
        )
    return Question(
        "open_question",
        "The producer reports an exit. The incumbent's actual position and reason remain unknown.",
        "Retail producer",
        "What did the incumbent put in writing and what terms remain available?",
        checks,
    )


def roof(records: list[dict]) -> Question:
    codes = {r["code"] for r in records}
    checks = {"H014": "Match the stated roof age and work to each roof section."}
    owner = "Chief engineer"
    if {"full_roof_reported", "survey_partial"} <= codes or {
        "survey_complete",
        "survey_partial",
    } <= codes:
        separate = any(
            paired(records, k, "survey_partial") for k in ("full_roof_reported", "survey_complete")
        )
        return Question(
            "discrepancy_for_review" if separate else "open_question",
            "Descriptions of the same roof differ. Verify which work was complete by the review date.",
            owner,
            "Which sections remain original? Provide the dated roof plan and closeout by section.",
            checks,
        )
    if "survey_complete" in codes and paired(records, "full_roof_reported", "survey_complete"):
        return Question(
            "corroborated",
            "The survey supports the reported replacement across the listed sections.",
            None,
            None,
            checks,
        )
    if "survey_partial" in codes and paired(records, "wing_invoice", "survey_partial"):
        return Question(
            "corroborated",
            "The survey and invoice agree on the limited scope of work. "
            "Retain the remaining sections' actual ages.",
            None,
            None,
            checks,
        )
    return Question(
        "open_question",
        "One wing's invoice cannot establish the condition of the other sections."
        if "wing_invoice" in codes
        else "The scope of roof work needs independent support.",
        owner,
        "Which sections were replaced, and what dated survey or closeout supports the remainder?",
        checks,
    )


def water(records: list[dict]) -> Question:
    return Question(
        "open_question",
        "Repeated water events warrant a separate review of cause and repair effectiveness.",
        "Engineering and claims leads",
        "Which incidents share a cause, and what repair and follow-up records cover those locations?",
        {
            "H023": "Reconcile incidents to claims and work orders.",
            "H024": "Check the response and recurrence after remediation.",
        },
    )


def shuttle(records: list[dict]) -> Question:
    codes = {r["code"] for r in records}
    employee = "employee_trip" in codes
    vendor = bool({"vendor_only_statement", "vendor_only_register", "vendor_contract"} & codes)
    checks = {
        "H074": "Identify the actual operator and vehicle owner, including relief trips.",
        "H062": "Check whether employees drive or ride together in the course of work.",
        "H045": "Check which party performs the service and what duties the hotel retains.",
        "H128": "Trace the relevant operator and underlying coverage into the requested excess layer.",
    }
    if vendor or "service_advertised" in codes:
        checks["H084"] = "Check the vendor agreement, substitutes and actual trip assignments."
    if employee:
        checks["H051"] = "Reconcile actual driving duties to the payroll records."
        checks["H089"] = "Check driver authorization for the trip."
    operator = "Front desk and transport dispatcher"
    if employee and {"vendor_only_statement", "vendor_only_register"} & codes:
        separate = any(
            paired(records, k, "employee_trip")
            for k in ("vendor_only_statement", "vendor_only_register")
        )
        return Question(
            "discrepancy_for_review" if separate else "open_question",
            "A vendor-only account and a staff trip for the same period need reconciliation. "
            "Records from one origin cannot establish an independent comparison."
            if not separate
            else "A vendor-only account conflicts with a staff trip in the same scope. Vehicle ownership remains a separate question.",
            operator,
            "Who drove the exception trip, whose vehicle was used and which other trips involved staff?",
            checks,
        )
    if employee:
        return Question(
            "open_question",
            "A staff trip is documented. The ownership schedule alone cannot explain business use.",
            operator,
            "Who employed and authorized the driver, which vehicle was used and how often does staff cover trips?",
            checks,
        )
    if paired(records, "vendor_contract", "vendor_only_register"):
        return Question(
            "corroborated",
            "The contract and trip register support vendor operation for the reviewed trips only. "
            "Employee errands, retained duties and insurance terms remain separate checks.",
            None,
            None,
            checks,
        )
    return Question(
        "open_question",
        "The vehicle schedule describes ownership. An advertised service can be outsourced."
        if {"no_owned_vehicles", "service_advertised"} <= codes
        else "Passenger service is indicated. Responsibility for scheduled and overflow trips remains unresolved.",
        operator,
        "Who actually provides scheduled and overflow trips when the usual operator is unavailable?",
        checks,
    )


# One binding per code. The application treats an observation as a claim with a source.
TOPICS = {
    "placement": ("reported_exit", "withdrawal_notice", "renewal_offer"),
    "roof": ("full_roof_reported", "wing_invoice", "survey_partial", "survey_complete"),
    "water": ("repeat_water_events",),
    "shuttle": (
        "no_owned_vehicles",
        "service_advertised",
        "vendor_only_statement",
        "employee_trip",
        "vendor_contract",
        "vendor_only_register",
    ),
}
TOPIC_BY_CODE = {code: topic for topic, codes in TOPICS.items() for code in codes}
HOTEL_METHODS = {"roof": roof, "water": water, "shuttle": shuttle}

"""Find page leads in host-approved excerpts. A match never establishes a fact."""

import re
from collections import defaultdict

# Use explicit phrases where generic terms like ownership or rental are ambiguous.
_EXIT = (
    r"incumbent|non[ -]?renewal|(?:not|never) renew(?:ed)?|leaving (?:this|the) territory"
    r"|renewal (?:offer|terms)|insurance (?:program|history)|prior carrier|expiring policy"
)
_ROOF = r"roofs?|roofing|(?:original|roof|rubber|tpo|epdm) membrane|membrane and flashing"
_WATER = r"water (?:entry|intrusion|leaks?|damage|ingress)|burst pipes?|escape of water"
_RIDES = r"airport (?:transfers?|trips?|rides?|transportation)|shuttles?|passenger transport"
_STAFF = r"(?:employee|staff|manager)s? (?:drive|drove|driving|drives|transport|transported)"
_PERSONAL = (
    r"(?:personal|employee[ -]owned|own private|their own) (?:vehicles?|cars?|autos?)"
    r"|non[ -]?owned (?:autos?|vehicles?)|mileage reimbursements?|unreimbursed (?:driving|mileage)"
)
_HIRED = (
    r"(?:hired|leased|rented|rental|hire) (?:autos?|cars?|vans?|trucks?|vehicles?)"
    r"|(?:auto|car|van|truck|vehicle) rentals?|cost of hire"
)
_PATTERNS = {
    key: re.compile(rf"\b(?:{pattern})\b")
    for keys, pattern in [
        (("H009", "BASE-B09"), _EXIT),
        (("H014", "BASE-P10"), _ROOF),
        (("H023", "H024"), _WATER),
        (("H062",), _STAFF),
        (("H074", "BASE-A01"), rf"{_RIDES}|{_STAFF}|fleet|vehicles?|driver provider"),
        (("H084",), rf"{_RIDES}|driver provider|transport(?:ation)? vendor|vendor drove"),
        (("H085", "BASE-A07"), _PERSONAL),
        (("H086", "BASE-A08"), _HIRED),
    ]
    for key in keys
}
_PHRASES_ONLY = {"H009", "BASE-B09", "H085", "H086", "BASE-A07", "BASE-A08"}
_ROW_KEYS = {
    "id",
    "line",
    "sector",
    "boundary",
    "title",
    "focus",
    "depth",
    "first",
    "other",
    "question",
    "method",
    "action",
    "owner",
    "sources",
}
_STOP = {"and", "the", "for", "with", "without", "versus", "from", "between", "other"}


def _terms(text):
    for word in re.findall(r"[a-z]{3,}", text):
        if word not in _STOP:
            yield (
                word[:-1]
                if len(word) > 3 and word.endswith("s") and not word.endswith("ss")
                else word
            )


def screen(rows: list[dict], pages: list[dict]) -> dict[str, list[dict]]:
    """Search a scoped catalog using D (file) and W (cached external) excerpts.

    A title hit requires two distinct terms near one another. Supplemental phrases
    catch hotel terminology. Return only pointers for review, including empty lists
    where no lead was located. The caller owns scope, authorization and freshness.
    """
    if not isinstance(rows, list) or not isinstance(pages, list):
        raise TypeError("Expected lists of scoped catalog rows and approved excerpts")
    hits = {}
    index = defaultdict(list)
    for row in rows:
        if not isinstance(row, dict) or set(row) != _ROW_KEYS:
            raise ValueError("Expected a catalog row")
        key, title = row["id"], row["title"]
        if (
            not isinstance(key, str)
            or not re.fullmatch(r"H[0-9]{3}|[A-Z]{2,4}-[A-Z][0-9]{2}", key)
            or key in hits
        ):
            raise ValueError("Expected a distinct check ID")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Expected a check title")
        hits[key] = set()
        if key not in _PHRASES_ONLY:
            for word in set(_terms(title.casefold())):
                index[word].append(key)
    patterns = {key: _PATTERNS[key] for key in hits if key in _PATTERNS}

    for page in pages:
        if not isinstance(page, dict) or set(page) != {"document", "page", "quote"}:
            raise ValueError("Expected document, page and quote only")
        ref, number, quote = page["document"], page["page"], page["quote"]
        if not isinstance(ref, str) or not re.fullmatch(r"[DW][1-9][0-9]*", ref):
            raise ValueError("Expected a D or W run reference")
        if type(number) is not int or number < 1 or not isinstance(quote, str) or not quote.strip():
            raise ValueError("Expected a positive page number and nonempty excerpt")
        text = " ".join(quote.casefold().split())
        pointer = (ref[0], len(ref), ref, number)
        for key, pattern in patterns.items():
            if pattern.search(text):
                hits[key].add(pointer)
        previous = {}
        for pos, word in enumerate(_terms(text)):
            for key in index.get(word, ()):
                if key in previous:
                    then, term = previous[key]
                    if term != word and pos - then <= 5:
                        hits[key].add(pointer)
                previous[key] = pos, word

    return {
        key: [{"document": ref, "page": number} for _, _, ref, number in sorted(matches)]
        for key, matches in hits.items()
    }

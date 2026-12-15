"""A lexical reference helps locate a page, never verify an underwriting claim."""

import unittest
from copy import deepcopy

from evaluation.compare import packet
from uw_intelligence import catalog
from uw_intelligence.engine import DISCIPLINES
from uw_intelligence.screening import screen


def excerpt(quote, document="D1", page=1):
    return {"document": document, "page": page, "quote": quote}


class ScreeningTests(unittest.TestCase):
    def setUp(self):
        self.rows = catalog.plan(sectors=["hotels"], lines=list(catalog.LINES))["rows"]

    def test_unlabelled_pages(self):
        expected = {
            "A": {"H074": ["D1", "D2"]},
            "B": {"H009": ["D1"], "H014": ["D2", "D3"], "H023": ["D4"]},
            "C": {"H084": ["D2", "D3", "D4"]},
            "D": {"H009": ["D1", "D6"], "H014": ["D2", "D3", "D5"], "H024": ["D4"]},
            "E": {"H062": ["D4"], "H084": ["D2", "D3", "D4"]},
        }
        for letter, checks in expected.items():
            with self.subTest(packet=letter):
                data = packet(letter)["packet"]
                rows = catalog.plan(
                    sectors=data["sectors"], lines=list(DISCIPLINES[data["agent"]])
                )["rows"]
                result = screen(rows, data["pages"])
                self.assertEqual(set(result), {r["id"] for r in rows})
                for key, refs in checks.items():
                    self.assertEqual(result[key], [{"document": ref, "page": 1} for ref in refs])
                for key in ("H085", "H086"):
                    self.assertFalse(result.get(key))

    def test_distinct_hired_personal_and_outsourced(self):
        pages = [
            excerpt("A third party provides airport transfers. The hotel owns no vehicles."),
            excerpt("Employees use personal cars for errands.", "D2"),
            excerpt("There was a rental van for emergencies.", "D3"),
            excerpt("Employee-owned vehicles are prohibited.", "D4"),
            excerpt("Rental agreements cover rooms only.", "D5"),
        ]
        result = screen(self.rows, pages)
        # Even a negated statement is a lead. Do not infer positive exposure.
        self.assertEqual([p["document"] for p in result["H085"]], ["D2", "D4"])
        self.assertEqual(result["H086"], [{"document": "D3", "page": 1}])
        self.assertEqual(result["H084"], [{"document": "D1", "page": 1}])

    def test_all_sectors_references_are_stable_and_unique(self):
        rows = catalog.plan(
            sectors=list(catalog.SECTORS), lines=list(catalog.LINES), locations=101
        )["rows"]
        pages = [
            excerpt("Grease and exhaust. Unit renovations.", "W1", 7),
            excerpt("WATER INTRUSION and batch traceability", "D10"),
            excerpt("Water intrusions. Loot prevention.", "D2", 2),
            excerpt("Tenant coordination work, fleet maintenance.", "W2"),
            excerpt("Warehouse services and roof tiles", "D2"),
        ]
        before = deepcopy(pages)
        result = screen(rows, pages)
        self.assertEqual(before, pages)
        self.assertEqual(result, screen(rows, pages[::-1] + pages))
        self.assertEqual(result["RS-P02"], [{"document": "W1", "page": 7}])
        for key in ("HA-P06", "CN-P10", "MF-G02", "RE-W04", "TR-G04", "H014"):
            self.assertTrue(result[key], key)
        self.assertEqual(
            result["CN-P10"],
            [
                {"document": "D2", "page": 2},
                {"document": "D10", "page": 1},
            ],
        )

    def test_scope_and_missing_sources(self):
        pages = [excerpt("The hotel has an account. Guests can call for service on request.")]
        self.assertFalse(any(screen(self.rows, pages).values()))
        self.assertEqual(screen([], pages), {})
        self.assertEqual(screen(self.rows, []), {r["id"]: [] for r in self.rows})
        rows = catalog.plan(sectors=["hotels"], lines=["property"])["rows"]
        self.assertNotIn("H074", screen(rows, [excerpt("Complimentary airport transfers")]))

    def test_strict_inputs(self):
        good = excerpt("Roof")
        for change in (
            [{"document": ref} for ref in ("", "d1", "D0", "D01", "D1 ", "W-1", "Q1", None)]
            + [{"page": p} for p in (0, 1.0, True, "4", None, -2)]
            + [{"quote": " "}, {"quote": 3}, {"evidence": "verified"}, {"tenant": 17}]
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                screen(self.rows, [good | change])
        row = self.rows[0]
        for bad in (None, [row, row], [row | {"title": None}], [row | {"extra": 1}]):
            with self.assertRaises((TypeError, ValueError)):
                screen(bad, [good])
        for bad in (None, [None], [{}], [good | {"document": "D١"}]):
            with self.assertRaises((TypeError, ValueError)):
                screen(self.rows, bad)


if __name__ == "__main__":
    unittest.main()

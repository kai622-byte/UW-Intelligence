"""Regression checks for the Phase 1 investigation catalog."""

import hashlib
import json
import unittest
from pathlib import Path

from uw_intelligence import catalog

_RAW = (Path(__file__).resolve().parents[1] / "intelligence/phase1/knowledge.json").read_bytes()
_DATA = json.loads(_RAW)


def _plan(**overrides):
    args = {"sectors": ["hotels"], "lines": list(catalog.LINES), "annual_revenue_usd": "8500000.00"}
    return catalog.plan(**(args | overrides))


def _rows(**overrides):
    return {r["id"]: r for r in _plan(**overrides)["rows"]}


class TestCatalog(unittest.TestCase):
    def test_edition_and_scope(self):
        self.assertEqual(catalog.VERSION, _DATA["version"])
        self.assertEqual(catalog.SHA256, hashlib.sha256(_RAW).hexdigest())
        self.assertEqual(len(catalog.SECTORS), 7)
        self.assertEqual(len(catalog.LINES), 5)
        for sector in catalog.SECTORS:
            with self.subTest(sector=sector):
                plan = _plan(sectors=[sector])
                self.assertEqual(plan["version"], catalog.VERSION)
                rows = plan["rows"]
                hotel = sector == "hotels"
                self.assertEqual(len(rows), 135 if hotel else 137)
                self.assertEqual(sum(r["focus"] for r in rows), 27 if hotel else 29)
                self.assertEqual(any(r["sector"] == "common" for r in rows), not hotel)
                full = _plan(sectors=[sector], locations=101)["rows"]
                self.assertEqual(len(full), len(rows) + 14)
                for line in catalog.LINES:
                    one = _plan(sectors=[sector], lines=[line, line], locations=101)["rows"]
                    self.assertEqual({r["line"] for r in one}, {None, line})
                    self.assertEqual(one, [r for r in full if r["line"] in (None, line)])

    def test_revenue_and_review_depth_are_independent(self):
        for amount, segment in [
            (None, "unknown"),
            ("0", "small"),
            ("9999999.99", "small"),
            ("10000000", "middle"),
            ("1000000000.00", "middle"),
            ("1000000000.01", "large"),
            ("99999999999999.99", "large"),
        ]:
            with self.subTest(amount=amount):
                scope = _plan(annual_revenue_usd=amount)
                self.assertEqual(scope["segment"], segment)
                self.assertEqual({r["depth"] for r in scope["rows"]}, {segment})
                self.assertIsNone(scope["portfolio"])
                overridden = _plan(annual_revenue_usd=amount, locations=101)
                self.assertTrue(overridden["portfolio"])
                self.assertEqual(overridden["segment"], segment)
                self.assertEqual({r["depth"] for r in overridden["rows"]}, {"large"})
        self.assertFalse(_plan(locations=100)["portfolio"])
        self.assertNotIn("LC-P01", _rows(locations=100))
        self.assertTrue(_rows(locations=101)["LC-P01"]["focus"])
        for sector in catalog.SECTORS:
            rows = _rows(sectors=[sector], annual_revenue_usd=None, large_casualty=True)
            self.assertEqual(sum(r["sector"] == "complex" for r in rows.values()), 11)
            for row in rows.values():
                if row["line"] in (None, "property"):
                    self.assertEqual(row["depth"], "unknown")
                    self.assertIn("Confirm the revenue period", row["method"])
                else:
                    self.assertEqual(row["depth"], "large")

    def test_mixed_scope_is_stable(self):
        sectors = list(catalog.SECTORS)
        rows = _plan(sectors=sectors, locations=101)["rows"]
        self.assertEqual(len(rows), 546)
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        self.assertEqual(sum(r["sector"] == "common" for r in rows), 85)
        self.assertEqual(sum(r["sector"] == "complex" for r in rows), 14)
        self.assertEqual(rows, _plan(sectors=[*reversed(sectors), "hotels"], locations=101)["rows"])
        reordered = _plan(sectors=sectors, locations=101, lines=list(reversed(catalog.LINES)))
        self.assertEqual(rows, reordered["rows"])
        mixed = _rows(sectors=["hotels", "restaurants"], lines=["commercial_auto"])
        self.assertTrue({"H084", "RS-A01", "BASE-A01"} <= mixed.keys())
        self.assertEqual(mixed["H084"]["owner"], _DATA["patterns"]["hotels"]["A"]["owner"])
        self.assertEqual(mixed["BASE-A01"]["owner"], _DATA["patterns"]["restaurants"]["A"]["owner"])

    def test_reference_limits_and_integrity(self):
        hotel = _DATA["hotel_reference"]
        records = {r["id"]: r for r in [*hotel["decisions"], *_DATA["criteria"]]}
        for row in _plan(sectors=list(catalog.SECTORS), locations=101)["rows"]:
            with self.subTest(check=row["id"]):
                record = records[row["id"]]
                for key in ("title", "owner", "first", "other", "method", "question", "action"):
                    self.assertTrue(row[key].strip())
                self.assertIsInstance(row["focus"], bool)
                self.assertEqual(row["boundary"], record.get("boundary", "compare"))
                if row["sector"] == "hotels":
                    entries = [hotel["sources"][k] for k in record["large"]["refs"]]
                    self.assertEqual(row["method"], record["large"]["firstAction"])
                    limits = [f"{e['use']} {e['limitations']}" for e in entries]
                else:
                    entries = [_DATA["sources"][k] for k in record["sources"]]
                    self.assertEqual(row["method"], record["large"])
                    limits = [e["limit"] for e in entries]
                self.assertEqual([s["limit"] for s in row["sources"]], limits)
                for source, entry in zip(row["sources"], entries, strict=True):
                    self.assertEqual(source["title"], entry["title"])
                    expected = entry["url"] if entry["url"] not in ("-", None) else ""
                    self.assertEqual(source["url"], expected)
                    self.assertTrue(source["url"] == "" or source["url"].startswith("https://"))
        _rows()["H084"]["sources"][0]["title"] = "changed"
        self.assertNotEqual(_rows()["H084"]["sources"][0]["title"], "changed")

    def test_hotel_boundaries(self):
        rows = _rows()
        self.assertTrue({"H125", "H126"}.isdisjoint(rows))
        self.assertIn("specialist", rows["H039"]["action"])
        self.assertIn("validated calculation", rows["H096"]["action"])
        self.assertIn("authorized reviewer", rows["H100"]["action"])
        self.assertTrue(rows["H014"]["focus"])
        self.assertFalse(rows["H023"]["focus"])

    def test_invalid_requests(self):
        bad_text = ("", "-1", "+1", "5.555", "123456789012345", "1e6", "1,200", " 2", "NaN")
        for amount in (*bad_text, 5, True, 1.0):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                _plan(annual_revenue_usd=amount)
        for key, invalid in {
            "sectors": [[], ["unknown"], "hotels", [None], [[]]],
            "lines": [[], ["P"], ["property", "unknown"], ["B"], None, "property", [{}]],
            "locations": [-1, 1.5, "100", False, 2**53],
            "large_casualty": [1, "false", None],
        }.items():
            for value in invalid:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    _plan(**{key: value})


if __name__ == "__main__":
    unittest.main()

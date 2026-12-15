"""Fictional cases with independent expected actions. No performance estimates."""

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from uw_intelligence import catalog
from uw_intelligence.engine import investigate, lookup

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "examples/investigations"


def case(key):
    return json.loads((CASES / f"hotel-{key}.json").read_text())


def topics(result):
    return {i["topic"]: i for i in result["issues"]}


class InvestigationTests(unittest.TestCase):
    def test_one_question_serves_four_lines(self):
        payload = case("casualty")
        result = investigate(payload)
        self.assertEqual(len(result["issues"]), 1)
        shuttle = result["issues"][0]
        self.assertEqual(shuttle["state"], "open_question")
        self.assertIn("overflow", result["next_question"]["question"])
        self.assertEqual({r["line"] for r in shuttle["checks"]}, set(catalog.LINES) - {"property"})
        self.assertEqual(len(shuttle["citations"]), 2)
        self.assertTrue(result["unreviewed_starting_checks"])
        self.assertNotIn("origin", json.dumps(shuttle["citations"]))
        self.assertNotIn("H014", json.dumps(result))
        self.assertFalse(
            set(result) & {"score", "price", "decline", "decision", "ready_for_rating", "tier"}
        )

    def test_document_corroboration_does_not_close_the_account(self):
        request = case("vendor")
        result = investigate(request)
        self.assertEqual(result["issues"][0]["state"], "corroborated")
        self.assertIsNone(result["next_question"])
        self.assertTrue(result["unreviewed_starting_checks"])
        self.assertIn("reviewed trips only", result["issues"][0]["reason"])
        request["observations"][-1]["stale"] = True
        changed = investigate(request)
        self.assertEqual(changed["held"][0]["state"], "recheck")
        self.assertEqual(changed["issues"][0]["state"], "open_question")
        self.assertEqual(changed["next_question"]["owner"], "Underwriter")

    def test_no_conflict_from_ownership_or_one_record(self):
        request = case("casualty")
        request["observations"] = request["observations"][:1]
        self.assertEqual(investigate(request)["issues"], [])
        request["observations"] = []
        blank = investigate(request)
        self.assertTrue(blank["unreviewed_starting_checks"])
        self.assertIsNone(blank["next_question"])
        self.assertEqual(blank["issues"], [])
        request = case("overflow")
        request["observations"].pop(-2)
        self.assertEqual(investigate(request)["issues"][0]["state"], "open_question")

    def test_new_employee_trip_expands_checks(self):
        request = case("overflow")
        saved = copy.deepcopy(request)
        result = investigate(request)
        self.assertEqual(request, saved)
        self.assertEqual(investigate(request), result)
        issue = result["issues"][0]
        self.assertEqual(issue["state"], "discrepancy_for_review")
        self.assertTrue({"H051", "H089"} <= {r["id"] for r in issue["checks"]})
        self.assertIn("whose vehicle", issue["question"])

    def test_scope_mismatch_or_failed_source_never_supports_conflict(self):
        for update, expected in [
            ({"subject": None}, "scope_check_needed"),
            *[
                ({"subject": case("overflow")["subject"] | {part: "Other"}}, "scope_check_needed")
                for part in ("entity", "period", "site")
            ],
            ({"evidence": "unevidenced"}, "source_check_needed"),
            ({"evidence": "not_found"}, "source_check_needed"),
            ({"stale": True}, "recheck"),
        ]:
            with self.subTest(update=update):
                request = case("overflow")
                request["observations"][-1].update(update)
                result = investigate(request)
                self.assertEqual(result["held"][0]["state"], expected)
                self.assertEqual(result["issues"][0]["state"], "open_question")
                self.assertNotIn("H051", json.dumps(result))
                self.assertNotIn("trip 181", json.dumps(result))

    def test_different_contracts_or_buildings_cannot_be_combined(self):
        for key in ("vendor", "overflow", "survey"):
            req = case(key)
            topic = "roof" if key == "survey" else "shuttle"
            req["observations"][-2 if key == "survey" else -1]["basis"] = "Other interest"
            result = investigate(req)
            self.assertNotIn(topic, topics(result))
            self.assertEqual(result["held"][0]["state"], "basis_check_needed")
            self.assertTrue(result["unreviewed_starting_checks"])

    def test_duplicate_origin_or_quote_is_not_corroboration(self):
        for key in ("origin", "quote"):
            request = case("overflow")
            request["observations"][-1][key] = request["observations"][-2][key].upper()
            result = investigate(request)
            self.assertEqual(result["issues"][0]["state"], "open_question")
        request = case("overflow")
        request["observations"][-1]["document"] = "D3"
        with self.assertRaisesRegex(ValueError, "origin"):
            investigate(request)

    def test_site_specific_roof_and_placement_separation(self):
        before = case("property")
        original = topics(investigate(before))
        self.assertEqual(original["roof"]["state"], "open_question")
        self.assertEqual(original["placement"]["state"], "open_question")
        after = case("survey")
        result = investigate(after)
        updated = topics(result)
        self.assertEqual(updated["roof"]["state"], "discrepancy_for_review")
        self.assertEqual(result["next_question"]["topic"], "roof")
        self.assertEqual(updated["placement"]["state"], "documented")
        self.assertEqual(updated["water"], original["water"])
        before["observations"].append(after["observations"][-1])
        placement_only = topics(investigate(before))
        self.assertEqual(placement_only["roof"], original["roof"])
        self.assertEqual(placement_only["water"], original["water"])
        self.assertIsNone(placement_only["placement"]["question"])

    def test_every_requested_line_can_run_alone(self):
        for line in catalog.LINES:
            with self.subTest(line=line):
                payload = case("survey" if line == "property" else "overflow")
                result = investigate(payload | {"lines": [line]})
                self.assertEqual(result["lines"], [line])
                self.assertTrue(
                    all(r["line"] in (None, line) for r in result["unreviewed_starting_checks"])
                )
                self.assertTrue(
                    all(c["line"] in (None, line) for i in result["issues"] for c in i["checks"])
                )

    def test_methods_are_scoped(self):
        req = case("casualty")
        row = lookup(req, "H084")
        self.assertEqual(row["line"], "commercial_auto")
        self.assertTrue(row["sources"])
        for rid in ["H014", "H125", "H126", "H096", "H100", "H039", "XX"]:
            with self.assertRaises(ValueError):
                lookup(req, rid)
        with self.assertRaises(ValueError):
            investigate(req | {"agent": "property"})
        with self.assertRaises(ValueError):
            investigate(req | {"lines": ["property"]})
        with self.assertRaises(ValueError):
            investigate(req | {"sectors": ["restaurants"]})
        for sec in catalog.SECTORS:
            payload = case("property")
            r = investigate(
                payload | {"sectors": [sec], "observations": payload["observations"][:1]}
            )
            self.assertEqual(
                r["issues"][0]["checks"][0]["id"], "H009" if sec == "hotels" else "BASE-B09"
            )

    def test_invalid_payloads_fail_closed(self):
        for change in [
            {"contract": "old"},
            {"agent": "other"},
            {"agent": []},
            {"reference": ""},
            {"subject": {}},
            {"lines": ["cyber"]},
            {"observations": {}},
            {"sectors": None},
            {"observations": [{}]},
            {"production_gap": 20000},
            {"price": 1},
        ]:
            with self.subTest(change=change), self.assertRaises((ValueError, TypeError)):
                investigate(case("casualty") | change)
        for change in [
            {"page": True},
            {"document": "F1"},
            {"quote": ""},
            {"evidence": "confirmed"},
            {"stale": "no"},
            {"origin": ""},
            {"code": "accept"},
            {"weight": 5},
        ]:
            req = case("casualty")
            req["observations"][0].update(change)
            with self.subTest(change=change), self.assertRaises((ValueError, TypeError)):
                investigate(req)

    def test_cli(self):
        for name in ("casualty", "vendor", "overflow", "property", "survey"):
            command = [
                sys.executable,
                "-B",
                "-m",
                "uw_intelligence",
                str(CASES / f"hotel-{name}.json"),
            ]
            output = subprocess.check_output(command, cwd=ROOT)
            self.assertEqual(json.loads(output), investigate(case(name)))
            self.assertIn(
                "SYN-HOTEL", subprocess.check_output(command + ["--brief"], text=True, cwd=ROOT)
            )

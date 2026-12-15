"""Admitted retail pricing is a host-side human review, separate from rating and disposition."""

import copy
import json
import unittest
from decimal import localcontext
from pathlib import Path

from uw_intelligence.pricing import review_pricing


def example(name):
    path = Path(__file__).resolve().parents[1] / "examples" / "pricing" / f"hotel-{name}.json"
    return json.loads(path.read_text())


class PricingTests(unittest.TestCase):
    def test_discretion_preserves_all_indications(self):
        proposal = example("discretion")
        original = copy.deepcopy(proposal)
        result = review_pricing(proposal, blockers=[])
        self.assertEqual(original, proposal)
        self.assertEqual(result["state"], "discretion_review")
        self.assertEqual(result["adequacy_pct"], "93.33")
        self.assertEqual(result["expected_result"], "3360.00")
        self.assertEqual(result["margin_pct"], "3.00")
        self.assertEqual(result, json.loads(json.dumps(result)))
        self.assertEqual(result, result | original)
        moved = review_pricing(proposal | {"broker_estimate": "90000.00"}, blockers=[])
        self.assertEqual(moved, result | {"broker_estimate": "90000.00"})

    def test_authority_rating_and_economics_are_independent(self):
        for change, state in (
            ({"premium": "120000.00", "economic_rationale": None}, "target_review"),
            ({"premium": "132000.01", "within_authority": False}, "needs_authority"),
            ({"premium": "107999.99"}, "below_floor"),
            ({"premium": "108000.00"}, "needs_pricing"),
            ({"premium": "108000.01"}, "discretion_review"),
            ({"premium": None}, "needs_pricing"),
            ({"technical_target": None}, "needs_pricing"),
            ({"economic_floor": None}, "needs_pricing"),
            ({"rating_support": None}, "needs_rating_support"),
            ({"within_authority": None}, "needs_authority"),
            ({"risk_understood": False}, "needs_evidence"),
            ({"economic_rationale": None}, "needs_rationale"),
        ):
            with self.subTest(change=change):
                result = review_pricing(example("discretion") | change, blockers=[])
                self.assertEqual(result["state"], state)
        result = review_pricing(example("discretion"), blockers=["Unverified roof history"])
        self.assertEqual(result["state"], "needs_evidence")
        self.assertIn("Unverified roof history", result["reasons"])

    def test_missing_costs_and_indication_are_unknown(self):
        proposal = example("discretion")
        for key in ("expected_losses", "technical_target", "economic_floor"):
            del proposal[key]
        result = review_pricing(proposal, blockers=[])
        self.assertIsNone(result["adequacy_pct"])
        self.assertIsNone(result["expected_result"])
        self.assertIsNone(result["margin_pct"])
        self.assertEqual(result["state"], "needs_pricing")

    def test_precision_and_currency_rounding_are_host_independent(self):
        with localcontext(prec=3):
            result = review_pricing(example("discretion") | {"premium": "112000.01"}, blockers=[])
            self.assertEqual(result["expected_result"], "3360.01")
            proposal = example("discretion") | {
                "premium": "200",
                "expected_losses": "0",
                "other_costs": "200.01",
            }
            result = review_pricing(proposal, blockers=[])
            self.assertEqual(result["expected_result"], "-0.01")
            self.assertEqual(result["margin_pct"], "-0.01")
            self.assertEqual(
                review_pricing(proposal | {"other_costs": "0"}, blockers=[])["margin_pct"], "100.00"
            )
            plan = example("promise")["improvement"] | {"full_term_savings": "10.01"}
            result = review_pricing(example("promise") | {"improvement": plan}, blockers=[])
            self.assertEqual(result["improvement"]["sensitivity"], "5.01")

    def test_subject_optional_for_standalone_review(self):
        self.assertNotIn("subject", review_pricing(example("discretion"), blockers=[]))
        proposal = example("promise")
        result = review_pricing(proposal, blockers=[])
        self.assertEqual(result["subject"], proposal["subject"])
        self.assertIsNot(result["subject"], proposal["subject"])
        with self.assertRaises(ValueError):
            review_pricing(proposal | {"subject": {"site": "Seaport"}}, blockers=[])

    def test_promise_only_is_a_sensitivity(self):
        result = review_pricing(example("promise"), blockers=["Water source unknown"])
        self.assertEqual(result["state"], "needs_evidence")
        self.assertEqual(result["expected_result"], "-20000.00")
        self.assertIsNone(result["economic_floor"])
        self.assertEqual(result["improvement"]["sensitivity"], "60000.00")
        self.assertEqual(result["improvement"]["credit"], "0.00")

    def test_exposure_weighted_scenarios_never_change_baseline(self):
        proposal = example("promise") | {"risk_understood": True}
        plan = proposal["improvement"] | {
            "status": "funded",
            "completion_probability": "0.8",
            "remaining_exposure": "0.25",
            "exposure_basis": "Seasonal forecast for the remaining months",
            "loss_mechanism": "Water through east membrane",
            "support": "Fictional engineering and pricing review",
        }
        for change, credit in (
            ({}, "24000.00"),
            ({"status": "verified", "completion_probability": None}, "30000.00"),
            ({"status": "promised"}, "0.00"),
            ({"effective_date": "2028-01-01"}, "0.00"),
            ({"effective_date": None}, "0.00"),
            ({"completion_probability": None}, "0.00"),
            ({"already_reflected": True}, "0.00"),
            ({"already_reflected": None}, "0.00"),
            ({"loss_mechanism": None}, "0.00"),
            ({"support": None}, "0.00"),
            ({"exposure_basis": None}, "0.00"),
        ):
            with self.subTest(change=change):
                result = review_pricing(proposal | {"improvement": plan | change}, blockers=[])
                self.assertEqual(result["improvement"]["credit"], credit)
                self.assertEqual(result["expected_result"], "-20000.00")
                self.assertEqual(result["technical_target"], "1077777.78")
        held = review_pricing(proposal | {"improvement": plan}, blockers=["Open loss source"])
        self.assertEqual(held["improvement"]["credit"], "0.00")

    def test_reject_invalid_inputs_and_unsupported_overrides(self):
        plan = example("promise")["improvement"]
        for change in (
            {"line": "home"},
            {"risk_understood": "yes"},
            {"within_authority": 1},
            {"policy_end": "2027-01-01"},
            {"policy_start": "2027-13-01"},
            {"reference": " "},
            {"terms_version": None},
            {"approval": True},
            {"premium": 112000},
            {"technical_target": "0.00"},
            {"premium": "NaN"},
            {"other_costs": "-50"},
            {"expected_losses": "-0.01"},
            {"premium": "1e10"},
            {"economic_floor": "1.001"},
            {"economic_rationale": " "},
            {"improvement": plan | {"remaining_exposure": "1.1"}},
            {"improvement": plan | {"completion_probability": 1}},
            {"improvement": plan | {"effective_date": "2026-12-31"}},
            {"improvement": plan | {"full_term_savings": "750000"}},
            {"improvement": plan | {"credit": "50000"}},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                review_pricing(example("promise") | change, blockers=[])

"""Branch-specific cases complement the five file replays."""

import unittest

from uw_intelligence.engine import CONTRACT, investigate


def review(agent, *codes):
    subject = {"entity": "Inn", "site": "Harbor", "period": "2026"}
    request = {
        "contract": CONTRACT,
        "reference": "SYN-2",
        "agent": agent,
        "sectors": ["hotels"],
        "lines": ["property", "commercial_auto"],
        "subject": subject,
        "observations": [
            {
                "code": code,
                "subject": subject,
                "basis": "Same subject for the test",
                "document": f"D{i}",
                "page": 1,
                "quote": f"Fictional passage under review {i}",
                "evidence": "verified",
                "origin": f"original {i}",
                "stale": False,
            }
            for i, code in enumerate(codes, 1)
        ],
    }
    return investigate(request)


class MethodTests(unittest.TestCase):
    def test_renewal_replaces_sales_claim_without_risk_inference(self):
        answer = review("property", "reported_exit", "renewal_offer")
        self.assertEqual(answer["next_question"]["owner"], "Retail producer")
        self.assertIn("requirement", answer["next_question"]["question"])
        self.assertEqual(answer["issues"][0]["state"], "open_question")
        self.assertEqual(len(answer["issues"]), 1)
        conflict = review("property", "withdrawal_notice", "renewal_offer")
        self.assertEqual(conflict["issues"][0]["state"], "discrepancy_for_review")

    def test_corroboration_applies_only_to_matching_roof_scope(self):
        for codes in (
            ("wing_invoice", "survey_partial"),
            ("full_roof_reported", "survey_complete"),
        ):
            report = review("property", *codes)
            self.assertEqual(report["issues"][0]["state"], "corroborated")
            self.assertIsNone(report["next_question"])
            self.assertTrue(report["unreviewed_starting_checks"])
        conflict = review("property", "survey_partial", "survey_complete")
        self.assertEqual(conflict["issues"][0]["state"], "discrepancy_for_review")

    def test_contract_does_not_imply_every_trip_was_outsourced(self):
        for codes in (
            ["vendor_contract"],
            ["service_advertised"],
            ["vendor_contract", "employee_trip"],
        ):
            result = review("casualty", *codes)
            self.assertEqual(result["issues"][0]["state"], "open_question")
            self.assertIsNotNone(result["next_question"])

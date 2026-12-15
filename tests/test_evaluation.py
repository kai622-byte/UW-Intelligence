import copy
import json
import unittest

from evaluation.compare import KEY, compare, empty_sheet, example, packet
from uw_intelligence.engine import investigate


class ReplayTests(unittest.TestCase):
    def test_packet_blinding_and_regression(self):
        # A software regression exercise. The engine receives typed inputs.
        # No blind agent has been run and there is no production baseline.
        actual = empty_sheet()
        for case, (key, _) in KEY.items():
            raw = json.dumps(packet(case))
            for field in ('"code"', '"origin"', '"evidence"', '"observations"', '"state"'):
                self.assertNotIn(field, raw)
            report = investigate(example(key))
            actual[case]["observations"] = {
                i["topic"]: {
                    "state": i["state"],
                    "documents": [s["document"] for s in i["citations"]],
                }
                for i in report["issues"]
            }
            actual[case]["unsupported_findings"] = 0
        missing = copy.deepcopy(actual)
        missing["D"]["observations"]["roof"]["documents"].remove("D5")
        missing["A"]["unsupported_findings"] = 1
        result = compare(missing, actual)
        self.assertEqual(result["expected_topics"], 9)
        self.assertTrue(all(not row["missed"] for row in result["candidate"].values()))
        self.assertEqual(
            result["candidate_minus_baseline"], {"supported_topics": 1, "unsupported_findings": -1}
        )

    def test_refuse_unmatched_or_unreviewed(self):
        for field, value in [
            ("sha256", "bad"),
            ("unsupported_findings", None),
            ("observations", {"shuttle": {"state": "open_question", "documents": ["D99"]}}),
        ]:
            with self.subTest(field=field):
                base = empty_sheet()
                for row in base.values():
                    row["unsupported_findings"] = 0
                other = copy.deepcopy(base)
                other["A"][field] = value
                with self.assertRaises(ValueError):
                    compare(base, other)

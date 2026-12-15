"""Replay the five workshop files and change one observation or assessment at a time."""

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from evaluation.compare import KEY, example, packet
from evaluation.workshop import build, cases
from uw_intelligence import catalog, engine
from uw_intelligence.agent import run_agent

ROOT = Path(__file__).resolve().parents[1]


def load(kind, name):
    return json.loads((ROOT / "examples" / kind / f"{name}.json").read_text())


def assessment(name):
    return load("assessments", name)


def topic_context(snapshot, topic, **inputs):
    issue = next(i for i in engine.investigate(snapshot)["issues"] if i["topic"] == topic)
    return {
        "subject": snapshot["subject"].copy(),
        "reference": snapshot["reference"],
        "topics": {
            topic: {"basis": issue["basis"], "reason": "Reviewed test assumption", **inputs}
        },
    }


def kinds(plan):
    return [(a["topic"], a["kind"]) for a in plan["actions"]]


class AgentTests(unittest.TestCase):
    def test_all_replays_are_read_only_and_scoped(self):
        for name, _ in KEY.values():
            request = example(name)
            before = copy.deepcopy(request)
            result = run_agent(request)
            self.assertEqual(request, before)
            self.assertEqual(result, json.loads(json.dumps(run_agent(request))))
            self.assertEqual(result["investigation"], engine.investigate(request))
            self.assertIsNone(result["pricing"])
            self.assertFalse(any("draft" in task for task in result["actions"]))
            checks = {c["id"] for c in result["screening"]}
            self.assertEqual(len(checks), result["investigation"]["candidate_count"])
            for task in result["actions"]:
                self.assertLessEqual(set(task["checks"]), checks)
                self.assertTrue(task["principles"] and task["reasons"] and task["sources"])

    def test_screen_pages_before_conclusions(self):
        for key in KEY:
            plan = run_agent(packet(key)["packet"])
            self.assertFalse(plan["investigation"]["issues"])
            self.assertEqual({a["kind"] for a in plan["actions"]}, {"review_lead"})
            docs = [a["sources"][0]["document"] for a in plan["actions"]]
            self.assertEqual(len(docs), len(set(docs)))
            self.assertNotIn('"quote"', json.dumps(plan))
        for sector in catalog.SECTORS:
            request = example("property") | {"observations": [], "sectors": [sector]}
            plan = run_agent(request)
            self.assertEqual(kinds(plan), [("screening", "collect_evidence")])
            self.assertTrue(all(c["state"] == "unreviewed" for c in plan["screening"]))

    def test_schedule_by_itself_is_a_lead_only(self):
        request = example("casualty")
        request["observations"] = request["observations"][:1]
        result = run_agent(request)
        self.assertEqual(kinds(result), [("screening", "review_lead")])
        self.assertEqual(result["actions"][0]["checks"], ["H074"])
        self.assertEqual(result["investigation"]["issues"], [])

    def test_workshop_uses_current_outputs(self):
        variants = cases()
        self.assertEqual(sum(len(options) for _, options in variants), 15)
        self.assertIn("draft", variants[0][1][1]["actions"][0])
        self.assertEqual(variants[4][1][0]["pricing"]["improvement"]["credit"], "0.00")
        self.assertEqual(variants[4][1][1]["findings"]["roof"], "open_question")
        self.assertEqual(variants[4][1][2]["findings"]["placement"], "open_question")
        self.assertEqual(
            [v["pricing"]["state"] for v in variants[5][1]],
            ["discretion_review", "needs_rationale", "needs_authority", "below_floor"],
        )
        self.assertIn("const cases = [[", build())

    def test_wait_for_materiality_and_source_search_before_drafting(self):
        request = example("casualty")
        context = assessment("transport-request")
        self.assertEqual(run_agent(request)["actions"][0]["kind"], "verify_records")
        plan = run_agent(request, context=context)
        drafts = [a["draft"] for a in plan["actions"] if "draft" in a]
        self.assertEqual(len(drafts), 1)
        self.assertIn("overflow", drafts[0]["question"])
        for impact, kind in (("limited", "monitor"), ("unknown", "assess_impact")):
            context["topics"]["shuttle"]["impact"] = impact
            plan = run_agent(request, context=context)
            self.assertIn(("shuttle", kind), kinds(plan))
            self.assertFalse(any("draft" in a for a in plan["actions"]))
        plan = run_agent(request, context=topic_context(request, "shuttle", impact="terms"))
        self.assertEqual(plan["actions"][0]["priority"], "high")
        self.assertNotIn("draft", plan["actions"][0])

    def test_verified_conflict_limits_expansion(self):
        req = example("overflow")
        plan = run_agent(req)
        top = plan["actions"][0]
        self.assertEqual(top["extension"], "related_only")
        self.assertEqual(top["priority"], "urgent")
        self.assertLessEqual({"H051", "H085", "H086", "H087", "H089"}, set(top["checks"]))
        self.assertNotIn("H095", top["checks"])
        context = topic_context(req, "shuttle", extension="recurring")
        with self.assertRaises(ValueError):
            run_agent(req, context=context)
        context["topics"]["shuttle"]["connection"] = "Several shift logs share this reporting gap."
        wider = run_agent(req, context=context)
        self.assertIn("H095", wider["actions"][0]["checks"])
        self.assertEqual(plan["investigation"], wider["investigation"])
        req["observations"][-1]["origin"] = req["observations"][-2]["origin"]
        with self.assertRaises(ValueError):
            run_agent(req, context=context)
        self.assertNotIn("extension", run_agent(req)["actions"][0])

    def test_new_or_held_leads_do_not_clear_an_issue(self):
        context = assessment("transport-request")
        for name in ("casualty", "vendor"):
            request = example(name)
            page = {"document": "W1", "page": 1, "quote": "Unconfirmed shuttle service flyer"}
            plan = run_agent(request | {"pages": [page]}, context=context)
            self.assertIn(("screening", "review_lead"), kinds(plan))
            self.assertIn(("shuttle", "reassess"), kinds(plan))
            self.assertNotIn(("shuttle", "stop"), kinds(plan))
            self.assertFalse(any("draft" in a for a in plan["actions"]))
            self.assertNotIn(page["quote"], json.dumps(plan))
        req = example("vendor")
        req["observations"][-1]["stale"] = True
        last = req["observations"][-1]
        req["pages"] = [{k: last[k] for k in ("document", "page", "quote")}]
        plan = run_agent(req)
        self.assertEqual(kinds(plan), [("shuttle", "recheck")])
        self.assertNotIn(last["quote"], json.dumps(plan))

    def test_sampling_does_not_reopen_reviewed_trips(self):
        req = example("vendor")
        result = run_agent(req)
        self.assertIn(("shuttle", "stop"), kinds(result))
        self.assertIn(("shuttle", "verify_sites"), kinds(result))
        self.assertIn(("business_driving", "measure_exposure"), kinds(result))
        self.assertIsNone(result["investigation"]["next_question"])
        self.assertIn(
            ("shuttle", "expand_sample"),
            kinds(run_agent(req, context=assessment("transport-sampling"))),
        )
        facts = {
            "severity": "ordinary",
            "variation": "low",
            "controls": "reliable",
            "common_practice": "verified",
        }
        for delta, kind in (
            ({}, "stop_sampling"),
            ({"controls": "weak"}, "expand_sample"),
            ({"severity": "high"}, "expand_sample"),
            ({"variation": "high"}, "expand_sample"),
            ({"common_practice": "different"}, "expand_sample"),
        ):
            run = run_agent(req, context=topic_context(req, "shuttle", **(facts | delta)))
            self.assertIn(("shuttle", kind), kinds(run))
            self.assertEqual(run["investigation"], result["investigation"])

    def test_incumbent_changes_priority_without_changing_findings(self):
        req = example("property")
        context = assessment("established-incumbent")
        ordinary = run_agent(req)
        run = run_agent(req, context=context)
        self.assertEqual(ordinary["investigation"], run["investigation"])
        self.assertEqual(ordinary["actions"][0]["priority"], "normal")
        self.assertEqual(run["actions"][0]["priority"], "urgent")
        self.assertEqual({a["topic"] for a in run["actions"]}, {"placement", "roof", "water"})
        req["observations"].append(example("survey")["observations"][-1])
        closed = run_agent(req, context=context)
        self.assertIn(("placement", "stop"), kinds(closed))
        self.assertEqual(closed["actions"][0]["topic"], "roof")
        self.assertFalse(any(a["priority"] == "urgent" for a in closed["actions"]))
        for field in ("source", "line", "period"):
            bad = copy.deepcopy(context)
            del bad["topics"]["placement"][field]
            with self.assertRaises(ValueError):
                run_agent(req, context=bad)

    def test_combined_pricing_never_overrides_property_findings(self):
        snap = example("survey")
        price = load("pricing", "hotel-promise")
        plan = run_agent(snap, pricing=price)
        self.assertEqual(plan["actions"][0]["topic"], "roof")
        self.assertIn(("placement", "stop"), kinds(plan))
        self.assertIn(("water", "verify_records"), kinds(plan))
        result = plan["pricing"]
        self.assertEqual(result["state"], "needs_evidence")
        self.assertEqual(result["expected_result"], "-20000.00")
        self.assertEqual(result["improvement"]["credit"], "0.00")
        self.assertEqual(result["improvement"]["sensitivity"], "60000.00")
        proposal = load("pricing", "hotel-discretion") | {
            "reference": snap["reference"],
            "subject": snap["subject"],
        }
        blocked = run_agent(snap, pricing=proposal)["pricing"]
        self.assertEqual(blocked["state"], "needs_evidence")
        self.assertIn("water", " ".join(blocked["reasons"]))
        for change in (
            {"reference": "another"},
            {"line": "commercial_auto"},
            {"subject": None},
            {"subject": snap["subject"] | {"site": "other"}},
        ):
            with self.assertRaises(ValueError):
                run_agent(snap, pricing=price | change)

    def test_boundaries(self):
        req = example("overflow") | {"lines": ["property", "excess"]}
        plan = run_agent(req)
        self.assertEqual(kinds(plan), [("shuttle", "verify_records")])
        self.assertEqual(plan["actions"][0]["checks"], ["H128"])
        for change in (
            {"basis": "other"},
            {"impact": "guess"},
            {"reason": ""},
            {"approved": True},
            {"incumbent": "specialist_on_account"},
            {"extension": "recurring"},
        ):
            with self.assertRaises(ValueError):
                run_agent(req, context=topic_context(req, "shuttle", **change))
        ctx = assessment("transport-request")
        for bad in (
            ctx | {"reference": "other"},
            ctx | {"subject": {}},
            ctx | {"price": 1},
            ctx | {"topics": {"unknown": {}}},
        ):
            with self.assertRaises(ValueError):
                run_agent(req, context=bad)
        with self.assertRaises(ValueError):
            run_agent(req | {"verified": True})

    def test_cli(self):
        def cli(*args, valid=True):
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "uw_intelligence", *args],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0 if valid else 2, proc.stderr)
            return proc.stdout

        price = "examples/pricing/hotel-promise.json"
        file = "examples/investigations/hotel-survey.json"
        self.assertIn(
            "supported benefit $0.00", cli(file, "--agent", "--pricing", price, "--brief")
        )
        self.assertEqual(
            json.loads(cli("--pricing", "examples/pricing/hotel-discretion.json"))["state"],
            "discretion_review",
        )
        cli(file, "--pricing", price, valid=False)
        cli(file, "--context", "missing", valid=False)
        cli("--agent", "--check", "H009", file, valid=False)
        cli(file, "--agent", "--pricing", "examples/pricing/hotel-discretion.json", valid=False)

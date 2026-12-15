"""Optional run-boundary checks against Workbench code. Only DB rows are stand-ins."""

import hashlib
import json
import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from uw_intelligence import catalog
from uw_intelligence.agent import run_agent
from uw_intelligence.engine import CITATION_KEYS, investigate
from uw_intelligence.workbench import review_run

ROOT = Path(__file__).resolve().parents[1]
WB = os.getenv("WORKBENCH_ROOT")


@unittest.skipUnless(WB, "Optional Workbench snapshot")
class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        from app.agent import kinds
        from app.agent.ledger import Ledger
        from app.agent.tools.base import Refused, ToolContext
        from app.enums import AgentKind, AgentRunStatus, Line, RoleKey
        from app.models import AgentRun, Document, Submission, User

        self.assertIn(Path(WB).resolve() / "api", Path(kinds.__file__).resolve().parents)
        self.assertEqual(set(catalog.LINES), set(Line))
        self.assertEqual(set(catalog.LINES), set().union(*kinds.LINES_OF.values()))
        self.refused = Refused
        self.Document = Document
        self.org = uuid4()
        self.user = SimpleNamespace(
            id=uuid4(), organisation_id=self.org, is_active=True, role_keys={RoleKey.UNDERWRITER}
        )
        self.sub = SimpleNamespace(
            id=uuid4(), organisation_id=self.org, reference="SYN-HOTEL-001", lines=list(Line)
        )
        self.run = SimpleNamespace(
            id=uuid4(),
            organisation_id=self.org,
            agent=AgentKind.CASUALTY,
            status=AgentRunStatus.WORKING,
            submission_id=self.sub.id,
            requested_by_user_id=self.user.id,
            skill_version_id=uuid4(),
        )
        self.db = {
            (User, self.user.id): self.user,
            (Submission, self.sub.id): self.sub,
            (AgentRun, self.run.id): self.run,
        }
        self.ctx = ToolContext(
            db=SimpleNamespace(get=lambda model, key: self.db.get((model, key))),
            run_id=self.run.id,
            organisation_id=self.org,
            submission_id=self.sub.id,
            user_id=self.user.id,
            agent=self.run.agent,
            skill_version_id=self.run.skill_version_id,
            web_enabled=False,
            ledger=Ledger(),
            model="synthetic",
        )
        self.load("hotel-overflow")

    def load(self, name):
        from app.agent.ledger import Ledger
        from app.enums import AgentKind

        self.ctx.ledger = ledger = Ledger()
        self.fixture = json.loads((ROOT / "examples/investigations" / f"{name}.json").read_text())
        self.run.agent = self.ctx.agent = AgentKind(self.fixture["agent"])
        self.citations = []
        self.docs = []
        for obs in self.fixture["observations"]:
            content = obs["quote"]
            doc = SimpleNamespace(
                id=uuid4(),
                organisation_id=self.org,
                submission_id=self.sub.id,
                sha256=hashlib.sha256(content.encode()).hexdigest(),
            )
            self.docs.append(doc)
            self.db[(self.Document, doc.id)] = doc
            ref = ledger.issue("document", str(doc.id), obs["origin"], record_id=doc.id)
            self.assertEqual(ref, obs["document"])
            ledger.pages[ref, obs["page"]] = content
            self.citations.append({k: obs[k] for k in CITATION_KEYS})

    def review(self, **extra):
        scope = {
            k: self.fixture[k]
            for k in ("sectors", "subject", "annual_revenue_usd", "locations", "large_casualty")
        }
        return review_run(self.ctx, **scope, citations=self.citations, **extra)

    def test_real_ledger_and_checker_all_fixtures(self):
        for name in (
            "hotel-casualty",
            "hotel-overflow",
            "hotel-vendor",
            "hotel-property",
            "hotel-survey",
        ):
            with self.subTest(name=name):
                self.load(name)
                report = self.review()
                self.assertEqual(report, investigate(self.fixture))
                self.assertNotIn(str(self.org), json.dumps(report))
                self.assertNotIn(str(self.docs[0].id), json.dumps(report))
                self.assertEqual(self.review(with_actions=True), run_agent(self.fixture))

    def test_action_mode_screens_unclassified_pages_within_run(self):
        self.load("hotel-survey")
        self.citations.clear()
        original = self.ctx.ledger.pages.copy()
        result = self.review(with_actions=True)
        self.assertFalse(result["investigation"]["issues"])
        self.assertIsNone(result["pricing"])
        self.assertIn("review_lead", {a["kind"] for a in result["actions"]})
        self.assertNotIn(original[("D6", 1)], json.dumps(result))
        self.assertNotIn(str(self.docs[-1].id), json.dumps(result))
        self.assertEqual(self.ctx.ledger.pages, original)
        self.docs[-1].submission_id = uuid4()
        with self.assertRaises(self.refused):
            self.review(with_actions=True)

    def test_unclassified_text_beside_a_citation_stays_a_lead(self):
        self.load("hotel-vendor")
        self.ctx.ledger.pages["D4", 1] += " The hotel rented vans for other events."
        plan = self.review(with_actions=True)
        leads = [a for a in plan["actions"] if a["kind"] == "review_lead"]
        self.assertEqual(len(leads), 1)
        self.assertIn("H086", leads[0]["checks"])
        self.assertNotIn("rented vans", json.dumps(plan))
        self.assertEqual(plan["investigation"], self.review())
        self.citations[-1]["evidence"] = "verified"
        with self.assertRaises(ValueError):
            self.review(with_actions=True)

    def test_unread_or_invented_quote_held_without_echo(self):
        for change in (
            {"page": 2},
            {"document": "D9"},
            {"quote": "Words that were never on the page."},
        ):
            with self.subTest(change=change):
                self.load("hotel-overflow")
                self.citations[-1].update(change)
                report = self.review()
                self.assertEqual(report["held"][0]["state"], "source_check_needed")
                self.assertEqual(report["issues"][0]["state"], "open_question")
                self.assertNotIn(self.citations[-1]["quote"], json.dumps(report))

    def test_caller_cannot_assert_verification(self):
        self.citations[-1]["evidence"] = "verified"
        with self.assertRaises(ValueError):
            self.review()

    def test_same_source_never_promoted(self):
        self.assertEqual(
            self.review(source_families={"D3": "same", "D4": "same"})["issues"][0]["state"],
            "open_question",
        )
        self.docs[-1].sha256 = self.docs[-2].sha256
        self.assertEqual(
            self.review(source_families={"D3": "one", "D4": "two"})["issues"][0]["state"],
            "open_question",
        )

    def test_context_permissions_and_identity(self):
        from app.enums import RoleKey

        for obj, attr, wrong in [
            (self.user, "is_active", False),
            (self.user, "role_keys", {RoleKey.PRICING_ACTUARY}),
            (self.sub, "organisation_id", uuid4()),
            (self.run, "organisation_id", uuid4()),
            (self.run, "requested_by_user_id", uuid4()),
            (self.run, "submission_id", uuid4()),
            (self.run, "agent", "property"),
            (self.run, "status", "finished"),
            (self.run, "skill_version_id", uuid4()),
            (self.docs[0], "submission_id", uuid4()),
            (self.docs[0], "organisation_id", uuid4()),
            (self.sub, "lines", ["property"]),
        ]:
            with self.subTest(attribute=attr):
                before = getattr(obj, attr)
                setattr(obj, attr, wrong)
                try:
                    with self.assertRaises(self.refused):
                        self.review()
                finally:
                    setattr(obj, attr, before)

    def test_host_controls_lines(self):
        from app.enums import Line

        self.sub.lines = [Line.EXCESS, Line.PROPERTY]
        result = self.review()
        self.assertEqual(result["lines"], ["excess"])
        self.assertEqual([c["id"] for c in result["issues"][0]["checks"]], ["H128"])

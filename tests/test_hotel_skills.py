"""The optional integration test uses only Workbench's local in-memory readers."""

import json
import os
import re
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from integration.hotel_skills.build import AGENTS, NOTES, SKILL, build

WORKBENCH = os.environ.get("WORKBENCH_ROOT")
NEW = {f"{agent}/{SKILL}/SKILL.md" for agent in AGENTS}


class HotelSkillsTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        for agent in AGENTS:
            path = self.base / agent / "recording-findings/SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"---\nname: recording-findings\ndescription: Test fixture\n---\n")
        (self.base / "README.md").write_bytes(b"Baseline notes\r\n")

    def test_full_draft(self):
        before = {
            p.relative_to(self.base).as_posix(): p.read_bytes() for p in self.base.rglob("*.md")
        }
        raw = build(self.base)
        self.assertEqual(raw, build(self.base))
        with ZipFile(BytesIO(raw)) as archive:
            self.assertEqual(set(archive.namelist()), before.keys() | NEW)
            for name, data in before.items():
                self.assertEqual(archive.read(name), data)
            for name in NEW:
                self.assertEqual(archive.read(name), (NOTES / name).read_bytes())

    def test_incomplete_baseline(self):
        (self.base / "casualty/recording-findings/SKILL.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing casualty"):
            build(self.base)

    def test_collision(self):
        entry = self.base / "property" / SKILL / "SKILL.md"
        entry.parent.mkdir()
        entry.write_text("Keep existing version")
        with self.assertRaisesRegex(ValueError, "Reconcile"):
            build(self.base)
        self.assertEqual(entry.read_text(), "Keep existing version")

    def test_method_scope(self):
        root = Path(__file__).resolve().parents[1]
        data = json.loads((root / "intelligence/phase1/knowledge.json").read_text())
        refs = {r["id"]: r["line"] for r in data["hotel_reference"]["decisions"]}
        expected = {
            "property": {"H009", "H014", "H023", "H024"},
            "casualty": {
                "H009",
                "H045",
                "H051",
                "H062",
                "H074",
                "H084",
                "H085",
                "H086",
                "H087",
                "H089",
                "H128",
            },
        }
        for agent in AGENTS:
            note = (NOTES / agent / SKILL / "SKILL.md").read_text()
            ids = set(re.findall(r"\bH\d{3}\b", note))
            self.assertEqual(ids, expected[agent])
            self.assertEqual({refs[i] for i in ids}, set("BP" if agent == "property" else "BAGWX"))

    @unittest.skipUnless(WORKBENCH, "Optional Workbench snapshot")
    def test_workbench_parser(self):
        from app.agent import skills

        repo = Path(WORKBENCH).resolve()
        self.assertIn(repo / "api", Path(skills.__file__).resolve().parents)
        base = repo / "synth/uw_synth/inputs/skills"
        files = skills.files_from_zip(build(base))
        before = {k: v for k, v in skills.files_from_folder(base).items() if k.endswith(".md")}
        self.assertEqual(files.keys() - before.keys(), NEW)
        self.assertEqual({k: files[k] for k in before}, before)
        tree = skills.read_tree(files)
        added = [f for f in tree if f.skill == SKILL]
        self.assertEqual(len(added), len(AGENTS))
        self.assertFalse(skills.figure_lines(added))
        self.assertTrue(all(len(skills.pages_of(f.content)) == 1 for f in added))


if __name__ == "__main__":
    unittest.main()

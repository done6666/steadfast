import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "steadfast"
TEMPLATES = SKILL / "templates"

sys.path.insert(0, str(SKILL / "scripts"))

import check  # noqa: E402


class TemplateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("PROJECT", "STATE", "DECISIONS", "MAP"):
            self.copy(f"{name}.md", f"docs/{name}.md")

    def copy(self, template, rel):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TEMPLATES / template, path)

    def test_fresh_setup_passes(self):
        self.assertEqual(check.check(self.root), [])

    def test_decision_and_area_templates_pass(self):
        self.copy("decision.md", "docs/decisions/2026-01-02-use-csv.md")
        self.copy("map-area.md", "docs/map/export.md")
        with open(self.root / "docs/DECISIONS.md", "a", encoding="utf-8") as decisions:
            decisions.write("- [Use CSV](decisions/2026-01-02-use-csv.md): opens everywhere\n")
        self.assertEqual(check.check(self.root), [])


class StandardTests(unittest.TestCase):
    def test_standard_states_the_limits(self):
        lines = (SKILL / "STANDARD.md").read_text(encoding="utf-8").splitlines()
        limits = {**check.LIMITS, "docs/map/": check.AREA_LIMIT}
        for rel, limit in limits.items():
            with self.subTest(rel):
                self.assertTrue(any(f"`{rel}" in line and f"{limit:,}" in line for line in lines),
                                f"no line gives {limit:,} for {rel}")


if __name__ == "__main__":
    unittest.main()

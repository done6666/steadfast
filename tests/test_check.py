import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "steadfast" / "scripts"))

import check  # noqa: E402


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("PROJECT", "STATE", "DECISIONS", "MAP"):
            self.write(f"docs/{name}.md", f"# {name}\n")

    def write(self, rel, text, encoding="utf-8"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode(encoding))

    def problems(self):
        return check.check(self.root)


class CheckTests(Case):
    def test_clean_project(self):
        self.assertEqual(self.problems(), [])

    def test_missing_file(self):
        (self.root / "docs/STATE.md").unlink()
        self.assertEqual(self.problems(), ["docs/STATE.md: missing"])

    def test_limit_counts_characters_not_bytes(self):
        self.write("docs/STATE.md", "ş" * 4000)
        self.assertEqual(self.problems(), [])
        self.write("docs/STATE.md", "ş" * 4001)
        self.assertEqual(self.problems(), ["docs/STATE.md: 4001 characters, limit 4000"])

    def test_area_map_limit(self):
        self.write("docs/map/billing.md", "a" * 12001)
        self.assertEqual(self.problems(), ["docs/map/billing.md: 12001 characters, limit 12000"])

    def test_limit_constants(self):
        self.assertEqual(check.LIMITS["docs/PROJECT.md"], 4000)
        self.assertEqual(check.LIMITS["docs/STATE.md"], 4000)
        self.assertEqual(check.LIMITS["docs/DECISIONS.md"], 12000)
        self.assertEqual(check.LIMITS["docs/MAP.md"], 12000)
        self.assertEqual(check.AREA_LIMIT, 12000)

    def test_broken_link(self):
        self.write("docs/STATE.md", "# State\n\n[x](nope.md)\n")
        self.assertEqual(self.problems(), ["docs/STATE.md:3: broken link: nope.md"])

    def test_links_that_are_fine(self):
        self.write("docs/a b.md", "x")
        self.write("docs/STATE.md", "[a](https://x.dev/y) [b](#now) [c](MAP.md#areas) "
                                    "[d](a%20b.md) [e](MAP.md \"Map\") [f](mailto:a@b.co)\n")
        self.assertEqual(self.problems(), [])

    def test_fenced_code_is_ignored(self):
        self.write("docs/STATE.md", "```\n[x](nope.md)\n```\n")
        self.assertEqual(self.problems(), [])

    def test_inline_code_is_ignored(self):
        self.write("docs/STATE.md", "Write `[x](nope.md)` like this.\n")
        self.assertEqual(self.problems(), [])

    def test_crlf_and_bom(self):
        self.write("docs/STATE.md", "\ufeff# State\r\n\r\n[x](nope.md)\r\n")
        self.assertEqual(self.problems(), ["docs/STATE.md:3: broken link: nope.md"])

    def test_not_utf8(self):
        self.write("docs/STATE.md", "# Durum ş\n", encoding="iso-8859-9")
        self.assertEqual(self.problems(), ["docs/STATE.md: not valid UTF-8"])

    def test_problem_order(self):
        self.write("docs/PROJECT.md", "[x](a.md)\n")
        self.write("docs/MAP.md", "[x](b.md)\n")
        self.write("docs/map/z.md", "[x](c.md)\n")
        self.write("docs/map/a.md", "[x](d.md)\n")
        self.write("docs/decisions/2026-01-01-x.md", "[x](e.md)\n")
        self.write("docs/STATE.md", "\n[x](g.md)\n[x](f.md)\n")
        got = [p.split(": broken")[0] for p in self.problems()]
        self.assertEqual(got, ["docs/PROJECT.md:1", "docs/STATE.md:2", "docs/STATE.md:3",
                               "docs/MAP.md:1", "docs/map/a.md:1", "docs/map/z.md:1",
                               "docs/decisions/2026-01-01-x.md:1"])

    def test_other_docs_untouched(self):
        self.write("docs/notes.md", "[x](nope.md)\n")
        self.assertEqual(self.problems(), [])


class FindRootTests(Case):
    def test_find_root_from_subdirectory(self):
        sub = self.root / "src/deep"
        sub.mkdir(parents=True)
        self.assertEqual(check.find_root(sub), self.root)

    def test_find_root_falls_back_to_start(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(check.find_root(Path(empty)), Path(empty))


class MainTests(Case):
    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main(list(argv))
        return code, out.getvalue()

    def test_clean(self):
        self.assertEqual(self.run_main(str(self.root)), (0, "steadfast: ok\n"))

    def test_problems(self):
        (self.root / "docs/STATE.md").unlink()
        self.assertEqual(self.run_main(str(self.root)), (1, "docs/STATE.md: missing\n"))

    def test_not_a_directory(self):
        code, _ = self.run_main(str(self.root / "nope"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()

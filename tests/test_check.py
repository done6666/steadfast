import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "steadfast" / "scripts"))

import check  # noqa: E402

HINT = " (if it is not a path, remove the backticks)"


def not_listed(name="2026-01-02-use-csv"):
    return ("active but not listed; docs/DECISIONS.md needs a row like: "
            f"- [Choice](decisions/{name}.md): reason")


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

    def forbid(self, rel):
        path = self.root / rel
        path.chmod(0)
        self.addCleanup(path.chmod, 0o700)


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

    def test_link_with_parentheses(self):
        self.write("src/app/(marketing)/page.tsx", "x")
        self.write("docs/STATE.md", "([p](../src/app/(marketing)/page.tsx)) "
                                    "[q](../src/app/(marketing)/page.tsx \"Page\")\n"
                                    "[r](../src/app/(shop)/page.tsx)\n")
        self.assertEqual(self.problems(),
                         ["docs/STATE.md:2: broken link: ../src/app/(shop)/page.tsx"])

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
        self.write("docs/decisions/2026-01-01-x.md", "[x](e.md)\nStatus: active\n")
        self.write("docs/DECISIONS.md", "- [x](decisions/2026-01-01-x.md)\n")
        self.write("docs/STATE.md", "\n[x](g.md)\n[x](f.md)\n")
        got = [p.split(": broken")[0] for p in self.problems()]
        self.assertEqual(got, ["docs/PROJECT.md:1", "docs/STATE.md:2", "docs/STATE.md:3",
                               "docs/MAP.md:1", "docs/map/a.md:1", "docs/map/z.md:1",
                               "docs/decisions/2026-01-01-x.md:1"])

    def test_problems_in_a_file_follow_line_order_file_level_first(self):
        self.write("docs/MAP.md", "`src/none/`\n[x](nope.md)\n" + "a" * 12000)
        self.assertEqual(self.problems(), [
            "docs/MAP.md: 12025 characters, limit 12000",
            "docs/MAP.md:1: path not found: src/none/" + HINT,
            "docs/MAP.md:2: broken link: nope.md",
        ])

    def test_other_docs_untouched(self):
        self.write("docs/notes.md", "[x](nope.md)\n")
        self.assertEqual(self.problems(), [])


D = "docs/decisions/2026-01-02-use-csv.md"
LIST = "- [Use CSV](decisions/2026-01-02-use-csv.md): x\n"


class MapTests(Case):
    def test_map_paths_and_names(self):
        self.write("src/billing/invoice.ts", "export function createInvoice() {}\n")
        self.write("docs/MAP.md", "`src/billing/` `src/billing/invoice.ts#createInvoice`\n")
        self.assertEqual(self.problems(), [])

    def test_map_missing_path_and_renamed_name(self):
        self.write("src/billing/invoice.ts", "export function issueInvoice() {}\n")
        self.write("docs/MAP.md", "`src/pdf/`\n`src/billing/invoice.ts#createInvoice`\n`src/billing#x`\n")
        self.assertEqual(self.problems(), [
            "docs/MAP.md:1: path not found: src/pdf/" + HINT,
            "docs/MAP.md:2: name not found: src/billing/invoice.ts#createInvoice",
            "docs/MAP.md:3: name not found: src/billing#x",
        ])

    def test_map_ignores_non_paths(self):
        self.write("docs/MAP.md", "`/api/users` `@scope/pkg` `~/x` `src/*/a.ts` `GET a/b` `http://a/b`\n"
                                  "```\n`src/none/`\n```\n")
        self.assertEqual(self.problems(), [])

    def test_map_missing_path_shows_whole_reference(self):
        self.write("docs/MAP.md", "`src/gone.py#main`\n")
        self.assertEqual(self.problems(), ["docs/MAP.md:1: path not found: src/gone.py#main" + HINT])

    def test_map_root_file_and_area_map(self):
        self.write("main.py", "def main(): pass\n")
        self.write("docs/map/core.md", "`./main.py#main` `./nope.py`\n")
        self.assertEqual(self.problems(), ["docs/map/core.md:1: path not found: ./nope.py" + HINT])

    def test_map_name_in_binary_and_non_utf8_target(self):
        (self.root / "bin.dat").write_bytes(b"\xff\xfe\x00needle\x80")
        self.write("old.txt", "Durum ş\n", encoding="iso-8859-9")
        self.write("docs/MAP.md", "`./bin.dat#needle` `./old.txt#Durum` `./old.txt#missing`\n")
        self.assertEqual(self.problems(), ["docs/MAP.md:1: name not found: ./old.txt#missing"])

    def test_map_unicode_name(self):
        self.write("a.py", "def şablon(): pass\n")
        self.write("docs/MAP.md", "`./a.py#şablon`\n")
        self.assertEqual(self.problems(), [])

    def test_map_name_may_hold_any_character(self):
        self.write("src/net/socket.cpp", "void Socket::open() {}\nbool operator<(A a);\n")
        self.write("docs/MAP.md", "`src/net/socket.cpp#Socket::open` `src/net/socket.cpp#operator<(A a)`\n"
                                  "`src/net/gone.cpp#Socket::open`\n`src/net/socket.cpp#Socket::close`\n"
                                  "`src/*.cpp#main` `#a/b`\n")
        self.assertEqual(self.problems(), [
            "docs/MAP.md:2: path not found: src/net/gone.cpp#Socket::open" + HINT,
            "docs/MAP.md:3: name not found: src/net/socket.cpp#Socket::close",
        ])

    def test_map_rule_does_not_apply_to_other_docs(self):
        self.write("docs/STATE.md", "`src/none/`\n")
        self.assertEqual(self.problems(), [])


class DecisionTests(Case):
    def decision(self, name="2026-01-02-use-csv", status="active"):
        self.write(f"docs/decisions/{name}.md", f"# T\n\nStatus: {status}\n")

    def test_decision_listed_once(self):
        self.decision()
        self.write("docs/DECISIONS.md", LIST)
        self.assertEqual(self.problems(), [])

    def test_decision_may_be_listed_in_area_map(self):
        self.decision()
        self.write("docs/map/export.md", "- [Use CSV](../decisions/2026-01-02-use-csv.md): x\n")
        self.assertEqual(self.problems(), [])

    def test_active_not_listed(self):
        self.decision()
        self.assertEqual(self.problems(), [f"{D}: {not_listed()}"])

    def test_map_md_does_not_count_as_list(self):
        self.decision()
        self.write("docs/MAP.md", LIST)
        self.assertEqual(self.problems(), [f"{D}: {not_listed()}"])

    def test_active_listed_twice(self):
        self.decision()
        self.write("docs/DECISIONS.md", LIST)
        self.write("docs/map/export.md", "- [Use CSV](../decisions/2026-01-02-use-csv.md): x\n")
        self.assertEqual(self.problems(), [f"{D}: listed 2 times"])

    def test_code_examples_do_not_count_as_listing(self):
        self.decision()
        self.write("docs/DECISIONS.md", LIST + "`[x](decisions/2026-01-02-use-csv.md)`\n"
                                        "```\n[x](decisions/2026-01-02-use-csv.md)\n```\n")
        self.assertEqual(self.problems(), [])

    def test_mention_of_listed_decision_is_not_a_listing(self):
        self.decision()
        self.write("docs/DECISIONS.md", LIST)
        self.write("docs/map/export.md", "See [Use CSV](../decisions/2026-01-02-use-csv.md).\n"
                                         "- Quotes: see [Use CSV](../decisions/2026-01-02-use-csv.md)\n"
                                         "- `a` [Use CSV](../decisions/2026-01-02-use-csv.md)\n")
        self.assertEqual(self.problems(), [])

    def test_mention_of_superseded_decision_is_not_a_listing(self):
        self.decision(status="superseded by 2026-02-03-use-xlsx")
        self.decision("2026-02-03-use-xlsx")
        self.write("docs/DECISIONS.md", "- [Use XLSX](decisions/2026-02-03-use-xlsx.md): replaces "
                                        "[CSV](decisions/2026-01-02-use-csv.md)\n")
        self.write("docs/map/export.md", "Was [CSV](../decisions/2026-01-02-use-csv.md).\n")
        self.assertEqual(self.problems(), [])

    def test_active_decision_only_mentioned(self):
        self.decision()
        self.write("docs/DECISIONS.md", "See [Use CSV](decisions/2026-01-02-use-csv.md).\n")
        self.assertEqual(self.problems(), [f"{D}: {not_listed()}"])

    def test_broken_mention_is_still_reported(self):
        self.write("docs/map/export.md", "See [x](../decisions/2026-01-02-gone.md).\n")
        self.assertEqual(self.problems(),
                         ["docs/map/export.md:1: broken link: ../decisions/2026-01-02-gone.md"])

    def test_row_list_markers_and_indent(self):
        self.decision()
        for start in ("- ", "* ", "+ ", "  - ", "-   ", "1. ", "12) "):
            with self.subTest(start):
                self.write("docs/DECISIONS.md", LIST.replace("- ", start, 1))
                self.assertEqual(self.problems(), [])

    def test_row_link_may_be_bold(self):
        self.decision()
        for mark in ("**", "__"):
            with self.subTest(mark):
                self.write("docs/DECISIONS.md",
                           f"- {mark}[Use CSV](decisions/2026-01-02-use-csv.md){mark}: x\n")
                self.assertEqual(self.problems(), [])

    def test_superseded_not_listed(self):
        self.decision(status="superseded by 2026-02-03-use-xlsx")
        self.decision("2026-02-03-use-xlsx")
        self.write("docs/DECISIONS.md", "- [Use XLSX](decisions/2026-02-03-use-xlsx.md): x\n")
        self.assertEqual(self.problems(), [])

    def test_superseded_but_still_listed(self):
        self.decision(status="superseded by 2026-02-03-use-xlsx")
        self.decision("2026-02-03-use-xlsx")
        self.write("docs/DECISIONS.md", LIST + "- [Use XLSX](decisions/2026-02-03-use-xlsx.md): x\n")
        self.assertEqual(self.problems(), [f"{D}: superseded but still listed"])

    def test_superseded_by_missing_decision(self):
        self.decision(status="superseded by 2026-02-03-use-xlsx")
        self.assertEqual(self.problems(),
                         [f"{D}: superseded by missing decision: 2026-02-03-use-xlsx"])

    def test_superseded_missing_successor_and_listed_gives_both(self):
        self.decision(status="superseded by 2026-02-03-use-xlsx")
        self.write("docs/DECISIONS.md", LIST)
        self.assertEqual(self.problems(), [
            f"{D}: superseded but still listed",
            f"{D}: superseded by missing decision: 2026-02-03-use-xlsx",
        ])

    def test_no_valid_status(self):
        self.write(D, "# T\n\nno status here\n")
        self.assertEqual(self.problems(), [f"{D}: no valid Status line"])
        self.decision(status="maybe")
        self.assertEqual(self.problems(), [f"{D}: no valid Status line"])
        self.decision(status="superseded by Use-XLSX")
        self.assertEqual(self.problems(), [f"{D}: no valid Status line"])

    def test_bad_file_name(self):
        self.write("docs/decisions/use-csv.md", "# T\n\nStatus: active\n")
        self.assertEqual(self.problems(),
                         ["docs/decisions/use-csv.md: file name must be YYYY-MM-DD-slug.md"])

    def test_bad_name_and_bad_status_reports_name_only(self):
        self.write("docs/decisions/use-csv.md", "# T\n\nStatus: maybe\n")
        self.assertEqual(self.problems(),
                         ["docs/decisions/use-csv.md: file name must be YYYY-MM-DD-slug.md"])

    def test_bad_file_still_listed_reports_one_message(self):
        self.write("docs/decisions/use-csv.md", "# T\n\nStatus: active\n")
        self.write("docs/DECISIONS.md", "- [x](decisions/use-csv.md)\n- [y](decisions/use-csv.md)\n")
        self.assertEqual(self.problems(),
                         ["docs/decisions/use-csv.md: file name must be YYYY-MM-DD-slug.md"])

    def test_decision_not_utf8_gives_only_utf8_message(self):
        self.write(D, "# T\n\nStatus: active ş\n", encoding="iso-8859-9")
        self.assertEqual(self.problems(), [f"{D}: not valid UTF-8"])

    def test_decision_crlf_and_bom(self):
        self.write(D, "\ufeff# T\r\n\r\nStatus: active\r\n")
        self.write("docs/DECISIONS.md", LIST)
        self.assertEqual(self.problems(), [])

    def test_decision_order_with_other_problems(self):
        self.decision("2026-01-05-b")
        self.decision("2026-01-04-a")
        self.write("docs/MAP.md", "`src/none/`\n")
        self.assertEqual(self.problems(), [
            "docs/MAP.md:1: path not found: src/none/" + HINT,
            "docs/decisions/2026-01-04-a.md: " + not_listed("2026-01-04-a"),
            "docs/decisions/2026-01-05-b.md: " + not_listed("2026-01-05-b"),
        ])


@unittest.skipIf(not hasattr(os, "geteuid") or os.geteuid() == 0, "needs a user whom chmod can lock out")
class UnreadableTests(Case):
    def test_unreadable_file(self):
        self.forbid("docs/STATE.md")
        self.write("docs/MAP.md", "[x](nope.md)\n")
        self.assertEqual(self.problems(), ["docs/STATE.md: cannot read: Permission denied",
                                           "docs/MAP.md:1: broken link: nope.md"])

    def test_unreadable_folders(self):
        self.write("docs/map/a.md", "x")
        self.write(D, "# T\n\nStatus: active\n")
        self.forbid("docs/map")
        self.forbid("docs/decisions")
        self.assertEqual(self.problems(), ["docs/map: cannot read: Permission denied",
                                           "docs/decisions: cannot read: Permission denied"])

    def test_unreadable_docs_folder(self):
        self.forbid("docs")
        self.assertEqual(self.problems(), [
            f"docs/{name}: cannot read: Permission denied"
            for name in ("PROJECT.md", "STATE.md", "DECISIONS.md", "MAP.md", "map", "decisions")])
        self.assertEqual(check.find_root(self.root / "docs"), self.root / "docs")

    def test_target_in_unreadable_folder(self):
        self.write("src/secret/a.py", "x")
        self.write("docs/MAP.md", "[a](../src/secret/a.py)\n`src/secret/a.py#x`\n")
        self.forbid("src/secret")
        self.assertEqual(self.problems(), [
            "docs/MAP.md:1: broken link: ../src/secret/a.py",
            "docs/MAP.md:2: path not found: src/secret/a.py#x" + HINT,
        ])


class OverlongTests(Case):
    LONG = "a" * 300

    def test_overlong_link_and_path(self):
        self.write("docs/MAP.md", f"[x]({self.LONG}.md)\n`src/{self.LONG}`\n")
        self.assertEqual(self.problems(), [f"docs/MAP.md:1: broken link: {self.LONG}.md",
                                           f"docs/MAP.md:2: path not found: src/{self.LONG}" + HINT])

    def test_overlong_successor(self):
        self.write(D, f"# T\n\nStatus: superseded by 2026-01-03-{self.LONG}\n")
        self.assertEqual(self.problems(),
                         [f"{D}: superseded by missing decision: 2026-01-03-{self.LONG}"])

    def test_overlong_root(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main([self.LONG]), 2)


class FolderInPlaceOfFileTests(Case):
    def test_folder_named_like_a_document(self):
        (self.root / "docs/STATE.md").unlink()
        (self.root / "docs/STATE.md").mkdir()
        (self.root / "docs/map/a.md").mkdir(parents=True)
        self.assertEqual(self.problems(), ["docs/STATE.md: missing"])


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

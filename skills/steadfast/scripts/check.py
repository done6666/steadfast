#!/usr/bin/env python3
"""Steadfast documentation checker. Read-only; standard library only.

Usage: python3 check.py [ROOT]
Exit codes: 0 clean, 1 problems found, 2 ROOT is not a directory.
"""
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, List, Tuple
from urllib.parse import unquote

LIMITS = {
    "docs/PROJECT.md": 4000,
    "docs/STATE.md": 4000,
    "docs/DECISIONS.md": 12000,
    "docs/MAP.md": 12000,
}
AREA_LIMIT = 12000

FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
# What precedes a link that begins a list item. Five or more spaces after the
# marker mean something else came first: prose_lines() blanks inline code.
ROW_START = re.compile(r"^\s*[-*+][ \t]{1,4}$")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
NOT_A_PATH = re.compile(r"[\s*<>{}$:]")
DECISION_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*$")
STATUS = re.compile(r"^Status:\s*(active|superseded by (\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*))\s*$")


class Doc:
    """One documentation file, decoded and ready for rules."""

    def __init__(self, root: Path, rel: str, text: str):
        self.root = root
        self.rel = rel
        self.text = text
        self.lines = text.split("\n")

    def prose_lines(self):
        """Yield (line number, text) outside fenced code, inline code blanked."""
        fence = None
        for number, line in enumerate(self.lines, 1):
            match = FENCE.match(line)
            if match:
                marker = match.group(1)
                if fence is None:
                    fence = marker
                elif fence == marker:
                    fence = None
                continue
            if fence is None:
                yield number, INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)

    def code_spans(self):
        """Yield (line number, inline code content) outside fenced code."""
        fence = None
        for number, line in enumerate(self.lines, 1):
            match = FENCE.match(line)
            if match:
                marker = match.group(1)
                if fence is None:
                    fence = marker
                elif fence == marker:
                    fence = None
                continue
            if fence is None:
                for span in INLINE_CODE.finditer(line):
                    ticks = len(span.group(1))
                    yield number, span.group(0)[ticks:-ticks]

    def links(self):
        """Yield (line number, target, resolved path, begins a list item) for local links outside code."""
        base = (self.root / self.rel).parent
        for number, line in self.prose_lines():
            for match in LINK.finditer(line):
                target = match.group(1)
                if target.startswith("#") or SCHEME.match(target):
                    continue
                path = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
                if not path:
                    continue
                resolved = self.root / path.lstrip("/") if path.startswith("/") else base / path
                yield number, target, resolved, bool(ROW_START.match(line[:match.start()]))


# A problem is (line number, message); line 0 means the whole file.
Problem = Tuple[int, str]
Rule = Callable[[Doc], List[Problem]]


def limit_rule(limit: int) -> Rule:
    def rule(doc: Doc) -> List[Problem]:
        if len(doc.text) > limit:
            return [(0, f"{len(doc.text)} characters, limit {limit}")]
        return []
    return rule


def link_rule(doc: Doc) -> List[Problem]:
    return [(number, f"broken link: {target}")
            for number, target, resolved, _ in doc.links() if not resolved.exists()]


def is_repo_path(text: str) -> bool:
    return ("/" in text and not NOT_A_PATH.search(text)
            and text[0] not in "/@~" and not text.startswith("#"))


def map_rule(doc: Doc) -> List[Problem]:
    problems = []
    for number, code in doc.code_spans():
        if not is_repo_path(code):
            continue
        path, _, name = code.partition("#")
        target = doc.root / path
        if not target.exists():
            problems.append((number, f"path not found: {code}"))
        elif name and not file_contains(target, name):
            problems.append((number, f"name not found: {code}"))
    return problems


def file_contains(path: Path, name: str) -> bool:
    """True if the file holds name as bytes; directories and unreadable files do not."""
    try:
        return path.is_file() and name.encode("utf-8") in path.read_bytes()
    except OSError:
        return False


def listed_decisions(root: Path) -> Counter:
    """Count list rows that begin with a decision link, in DECISIONS.md and area maps."""
    listed: Counter = Counter()
    decisions = os.path.normpath(root / "docs" / "decisions")
    rels = ["docs/DECISIONS.md"]
    area = root / "docs" / "map"
    if area.is_dir():
        rels += [f"docs/map/{p.name}" for p in sorted(area.glob("*.md"))]
    for rel in rels:
        try:
            doc = load(root, rel)
        except (OSError, UnicodeDecodeError):
            continue
        for _, _, resolved, is_row in doc.links():
            if not is_row:
                continue
            resolved = os.path.normpath(resolved)
            if os.path.dirname(resolved) == decisions:
                listed[os.path.basename(resolved)] += 1
    return listed


def decision_rule(listed: Counter) -> Rule:
    def rule(doc: Doc) -> List[Problem]:
        file_name = doc.rel.rsplit("/", 1)[-1]
        if not DECISION_NAME.match(file_name[:-3]):
            return [(0, f"file name must be YYYY-MM-DD-slug.md")]
        status = next((line for line in doc.lines if line.startswith("Status:")), "")
        match = STATUS.match(status)
        if not match:
            return [(0, f"no valid Status line")]
        count = listed[file_name]
        if match.group(1) == "active":
            if count == 0:
                return [(0, f"active but not listed")]
            if count > 1:
                return [(0, f"listed {count} times")]
            return []
        problems = []
        if count:
            problems.append((0, f"superseded but still listed"))
        successor = match.group(2)
        if not (doc.root / "docs" / "decisions" / f"{successor}.md").is_file():
            problems.append((0, f"superseded by missing decision: {successor}"))
        return problems
    return rule


def targets(root: Path):
    """Yield (relative path, rules, required) in reporting order."""
    for rel, limit in LIMITS.items():
        rules = [limit_rule(limit), link_rule]
        if rel == "docs/MAP.md":
            rules.append(map_rule)
        yield rel, rules, True
    area = root / "docs" / "map"
    if area.is_dir():
        for path in sorted(area.glob("*.md")):
            yield f"docs/map/{path.name}", [limit_rule(AREA_LIMIT), link_rule, map_rule], False
    folder = root / "docs" / "decisions"
    if folder.is_dir():
        rules = [decision_rule(listed_decisions(root)), link_rule]
        for path in sorted(folder.glob("*.md")):
            yield f"docs/decisions/{path.name}", rules, False


def load(root: Path, rel: str) -> Doc:
    """Read one file as a Doc; raises OSError or UnicodeDecodeError."""
    text = (root / rel).read_bytes().decode("utf-8-sig")
    return Doc(root, rel, text.replace("\r\n", "\n"))


def check(root: Path) -> List[str]:
    problems: List[str] = []
    for rel, rules, required in targets(root):
        if not (root / rel).is_file():
            if required:
                problems.append(f"{rel}: missing")
            continue
        try:
            doc = load(root, rel)
        except UnicodeDecodeError:
            problems.append(f"{rel}: not valid UTF-8")
            continue
        found = [problem for rule in rules for problem in rule(doc)]
        for number, message in sorted(found, key=lambda problem: problem[0]):
            problems.append(f"{rel}:{number}: {message}" if number else f"{rel}: {message}")
    return problems


def find_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "docs" / "PROJECT.md").is_file():
            return candidate
    return start


def main(argv: List[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    root = Path(argv[0]) if argv else find_root(Path.cwd())
    if not root.is_dir():
        print(f"steadfast: not a directory: {root}")
        return 2
    problems = check(root)
    for problem in problems:
        print(problem)
    if not problems:
        print("steadfast: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

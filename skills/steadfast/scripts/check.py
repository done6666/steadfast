#!/usr/bin/env python3
"""Steadfast documentation checker. Read-only; standard library only.

Usage: python3 check.py [ROOT]
Exit codes: 0 clean, 1 problems found, 2 ROOT is not a directory.
"""
import re
import sys
from pathlib import Path
from typing import Callable, List, Optional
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
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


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


Rule = Callable[[Doc], List[str]]


def limit_rule(limit: int) -> Rule:
    def rule(doc: Doc) -> List[str]:
        if len(doc.text) > limit:
            return [f"{doc.rel}: {len(doc.text)} characters, limit {limit}"]
        return []
    return rule


def link_rule(doc: Doc) -> List[str]:
    problems = []
    base = (doc.root / doc.rel).parent
    for number, line in doc.prose_lines():
        for match in LINK.finditer(line):
            target = match.group(1)
            if target.startswith("#") or SCHEME.match(target):
                continue
            path = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
            if not path:
                continue
            resolved = doc.root / path.lstrip("/") if path.startswith("/") else base / path
            if not resolved.exists():
                problems.append(f"{doc.rel}:{number}: broken link: {target}")
    return problems


def targets(root: Path):
    """Yield (relative path, rules) in reporting order. Mandatory files are required."""
    for rel, limit in LIMITS.items():
        yield rel, [limit_rule(limit), link_rule], True
    for folder, rules in (("docs/map", [limit_rule(AREA_LIMIT), link_rule]),
                          ("docs/decisions", [link_rule])):
        directory = root / folder
        if directory.is_dir():
            for path in sorted(directory.glob("*.md")):
                yield f"{folder}/{path.name}", rules, False


def check(root: Path) -> List[str]:
    problems: List[str] = []
    for rel, rules, required in targets(root):
        path = root / rel
        if not path.is_file():
            if required:
                problems.append(f"{rel}: missing")
            continue
        try:
            text = path.read_bytes().decode("utf-8-sig")
        except UnicodeDecodeError:
            problems.append(f"{rel}: not valid UTF-8")
            continue
        doc = Doc(root, rel, text.replace("\r\n", "\n"))
        for rule in rules:
            problems.extend(rule(doc))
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

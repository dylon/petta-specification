#!/usr/bin/env python3
"""Reject placeholder language in specification and mechanization files."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK_DIRS = [ROOT / "README.md", ROOT / "docs", ROOT / "spec", ROOT / "mechanization", ROOT / "verification"]
FORBIDDEN = [
    r"\bTODO\b",
    r"\bstub\b",
    r"\bdefer(?:red|s|ring)?\b",
    r"\bunknown\b",
    r"\btest obligation\b",
    r"\bnot specified\b",
    r"\bproof obligation\b",
    r"\bAdmitted\b",
    r"\badmit\b",
    r"\bAbort\.",
]


def files() -> list[Path]:
    out: list[Path] = []
    for root in CHECK_DIRS:
        if root.is_file():
            out.append(root)
        else:
            out.extend(path for path in root.rglob("*") if path.is_file() and path.suffix in {".md", ".py", ".v", ""})
    return sorted(out)


def main() -> int:
    failures: list[str] = []
    for path in files():
        text = path.read_text(errors="replace")
        for pattern in FORBIDDEN:
            for match in re.finditer(pattern, text, re.I):
                line = text.count("\n", 0, match.start()) + 1
                failures.append(f"{path.relative_to(ROOT)}:{line}: {match.group(0)}")
    if failures:
        print("Forbidden placeholder language found:")
        for item in failures:
            print(f"  - {item}")
        return 1
    print("OK: no forbidden placeholder language found")
    return 0


if __name__ == "__main__":
    sys.exit(main())

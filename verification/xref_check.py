#!/usr/bin/env python3
"""Lightweight local cross-reference checker."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    missing: list[str] = []
    for path in list((ROOT / "spec").glob("*.md")) + [ROOT / "README.md"]:
        text = path.read_text()
        for ref in re.findall(r"`([^`]+\.md)`", text):
            candidate = (path.parent / ref).resolve()
            if not candidate.exists():
                candidate = (ROOT / ref).resolve()
            if not candidate.exists():
                missing.append(f"{path.relative_to(ROOT)} -> {ref}")
    if missing:
        print("Missing markdown references:")
        for item in missing:
            print(f"  - {item}")
        return 1
    print("OK: markdown file references resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())


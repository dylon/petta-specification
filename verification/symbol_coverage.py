#!/usr/bin/env python3
"""Check PeTTa source symbols against spec/B-symbols.md.

This is intentionally source-aware and conservative. It extracts:
- initial register_fun list entries from src/metta.pl
- special-form heads from translator.pl branches of the form HV == symbol
- stream-op rewrite heads from rewrite_streamops clauses
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PETTA = (ROOT / "../PeTTa").resolve()
SPEC = ROOT / "spec" / "B-symbols.md"


def atom_text(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("'") and raw.endswith("'"):
        raw = raw[1:-1]
    return raw.replace("\\\\", "\\")


def split_prolog_list(text: str) -> list[str]:
    out: list[str] = []
    cur: list[str] = []
    quote = False
    escape = False
    depth = 0
    for ch in text:
        if escape:
            cur.append(ch)
            escape = False
            continue
        if ch == "\\":
            cur.append(ch)
            escape = True
            continue
        if ch == "'":
            quote = not quote
            cur.append(ch)
            continue
        if not quote and ch in "([":
            depth += 1
        elif not quote and ch in ")]":
            depth -= 1
        if ch == "," and not quote and depth == 0:
            item = "".join(cur).strip()
            if item:
                out.append(atom_text(item))
            cur = []
        else:
            cur.append(ch)
    item = "".join(cur).strip()
    if item:
        out.append(atom_text(item))
    return out


def extract_registered(metta_pl: str) -> set[str]:
    m = re.search(r":-\s*maplist\(register_fun,\s*\[(.*?)\]\)\.", metta_pl, re.S)
    if not m:
        raise RuntimeError("could not find register_fun list in src/metta.pl")
    return set(split_prolog_list(m.group(1)))


def extract_special_forms(translator_pl: str) -> set[str]:
    forms = set()
    for m in re.finditer(r"HV\s*==\s*('[^']+'|[A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]+)", translator_pl):
        forms.add(atom_text(m.group(1)))
    for m in re.finditer(r"^rewrite_streamops\(\[('[^']+'|[A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]+)", translator_pl, re.M):
        forms.add(atom_text(m.group(1)))
    return forms


def main() -> int:
    metta_pl = (PETTA / "src" / "metta.pl").read_text()
    translator_pl = (PETTA / "src" / "translator.pl").read_text()
    spec = SPEC.read_text()

    symbols = extract_registered(metta_pl) | extract_special_forms(translator_pl)
    missing = sorted(sym for sym in symbols if f"`{sym}`" not in spec)
    if missing:
        print("Missing symbols in spec/B-symbols.md:")
        for sym in missing:
            print(f"  - {sym}")
        return 1
    print(f"OK: {len(symbols)} extracted PeTTa symbols are documented")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check syntactic head occurrence for every native PeTTa surface.

This is a smoke gate. It does not prove that every normative behavior branch is
asserted by an expected file.
"""

from __future__ import annotations

import sys
from pathlib import Path

from generate_inventory import ROOT, registered_symbols, special_forms, strip_metta_comments_raw_quotes

TOKEN_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_!@#$%^&*+-/<>=?.|\\")


def tokens(text: str) -> list[str]:
    text = strip_metta_comments_raw_quotes(text)
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch in "()":
            out.append(ch)
            i += 1
            continue
        if ch == '"':
            i += 1
            while i < len(text):
                if text[i] == '"':
                    i += 1
                    break
                i += 1
            continue
        start = i
        while i < len(text) and text[i] in TOKEN_CHARS:
            i += 1
        if i == start:
            i += 1
        else:
            out.append(text[start:i])
    return out


def exercised_heads(text: str) -> set[str]:
    ts = tokens(text)
    heads: set[str] = set()
    for i, token in enumerate(ts[:-1]):
        if token == "(" and ts[i + 1] not in {"(", ")", "!"}:
            heads.add(ts[i + 1])
    return heads


def main() -> int:
    conformance = ROOT / "conformance"
    text = "\n".join(path.read_text(errors="replace") for path in conformance.rglob("*.metta"))
    heads = exercised_heads(text)
    required = sorted(set(registered_symbols()) | set(special_forms()))
    missing = [symbol for symbol in required if symbol not in heads]
    if missing:
        print("Conformance tests do not mention these native symbols/forms as S-expression heads:")
        for symbol in missing:
            print(f"  - {symbol}")
        return 1
    print(f"OK: conformance mentions all {len(required)} native symbols/forms as S-expression heads")
    return 0


if __name__ == "__main__":
    sys.exit(main())

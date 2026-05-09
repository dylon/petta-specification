#!/usr/bin/env python3
"""Check that source-extracted PeTTa symbols have normative semantic rows."""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

from generate_inventory import ROOT, OUT_DIR, registered_symbols, special_forms

NORMATIVE_FILES = [
    ROOT / "spec" / "12-builtin-reference.md",
    ROOT / "spec" / "13-language-feature-reference.md",
]


def split_markdown_row(line: str) -> list[str]:
    cells: list[str] = []
    cur: list[str] = []
    in_code = False
    stripped = line.strip()
    for ch in stripped[1:-1]:
        if ch == "`":
            in_code = not in_code
            cur.append(ch)
        elif ch == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    cells.append("".join(cur).strip())
    return cells


def markdown_table_rows(path: Path) -> dict[str, str]:
    rows: dict[str, str] = {}
    for line in path.read_text().splitlines():
        if not line.startswith("|"):
            continue
        if re.match(r"^\|\s*-+", line):
            continue
        parts = split_markdown_row(line)
        if not parts or parts[0].lower() in {"symbol", "form", "feature", "file"}:
            continue
        symbols = re.findall(r"`([^`]+)`", parts[0])
        if not symbols:
            continue
        detail = parts[-1] if len(parts) > 1 else ""
        if len(detail) < 12:
            continue
        for symbol in symbols:
            rows[symbol] = f"{path.relative_to(ROOT)}: {line.strip()}"
    return rows


def coverage_rows() -> dict[str, str]:
    rows: dict[str, str] = {}
    for path in NORMATIVE_FILES:
        rows.update(markdown_table_rows(path))
    return rows


def symbol_kind(symbol: str, registered: set[str], forms: set[str]) -> str:
    if symbol in registered and symbol in forms:
        return "registered + translator"
    if symbol in registered:
        return "registered"
    return "translator"


def html_code(text: str) -> str:
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "&#124;")
    )
    return f"<code>{escaped}</code>"


def table_text(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "&#124;")
    )


def render_matrix(rows: dict[str, str]) -> str:
    registered = set(registered_symbols())
    forms = set(special_forms())
    symbols = sorted(registered | forms)
    lines = [
        "# Generated Semantic Coverage Matrix",
        "",
        "Source: `../PeTTa/src/metta.pl` and `../PeTTa/src/translator.pl`.",
        "A symbol is covered only when it appears in the first cell of a",
        "normative table row in `spec/12-builtin-reference.md` or",
        "`spec/13-language-feature-reference.md`.",
        "",
        "| Symbol | Source kind | Normative row |",
        "| --- | --- | --- |",
    ]
    for symbol in symbols:
        row = table_text(rows.get(symbol, "MISSING"))
        lines.append(f"| {html_code(symbol)} | {symbol_kind(symbol, registered, forms)} | {row} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    rows = coverage_rows()
    required = set(registered_symbols()) | set(special_forms())
    missing = sorted(required - set(rows))
    if missing:
        print("Missing normative semantic rows:")
        for symbol in missing:
            print(f"  - {symbol}")
        return 1

    content = render_matrix(rows)
    out = OUT_DIR / "semantic-coverage.md"
    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out.write_text(content)
        print(f"wrote {out.relative_to(ROOT)}")
        return 0

    if args.check:
        old = out.read_text() if out.exists() else ""
        if old != content:
            print(f"OUTDATED: {out.relative_to(ROOT)}")
            for line in difflib.unified_diff(
                old.splitlines(), content.splitlines(), fromfile="current", tofile="generated", lineterm=""
            ):
                print(line)
            return 1
        print("OK: semantic coverage matrix is current")
        return 0

    print(f"OK: {len(required)} source-extracted symbols have normative semantic rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())

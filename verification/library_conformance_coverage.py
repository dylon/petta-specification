#!/usr/bin/env python3
"""Check executable or source-normative gate coverage for bundled library exports."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from generate_inventory import ROOT, library_exports, strip_metta_comments_raw_quotes

SOURCE_NORMATIVE_GATED_FILES = {
    # These gate-heavy libraries are specified by their source definitions in
    # spec/14 and generated inventories. Base conformance still exercises the
    # native language and selected library effects without requiring every
    # optional backend or corpus scenario in every run.
    "lib_pln.metta",
    "lib_nars.metta",
    "lib_roman.metta",
    "lib_mm2.metta",
    "lib_patrick.metta",
    "lib_vector.metta",
    "lib_combinatorics.metta",
    "lib_datastructures.metta",
    "lib_llm.metta",
    "lib_llm.py",
    "lib_import.metta",
    "lib_spaces.metta",
    "lib_zar.metta",
    "lib_zar.pl",
}

TOKEN_CHARS = r"A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\"


def uses_symbol(symbol: str, text: str) -> bool:
    text = strip_metta_comments_raw_quotes(text)
    pattern = re.compile(rf"(?<![{TOKEN_CHARS}]){re.escape(symbol)}(?![{TOKEN_CHARS}])")
    return bool(pattern.search(text))


def main() -> int:
    conformance_text = strip_metta_comments_raw_quotes(
        "\n".join(path.read_text(errors="replace") for path in (ROOT / "conformance").rglob("*.metta"))
    )
    missing: list[str] = []
    source_normative = 0
    checked = 0
    for name, _gate, exports in library_exports():
        for export in exports:
            if name in SOURCE_NORMATIVE_GATED_FILES:
                source_normative += 1
                continue
            checked += 1
            symbol = export.split("/", 1)[0]
            if not uses_symbol(symbol, conformance_text):
                missing.append(f"{name}:{export}")
    if missing:
        print("Library exports without executable conformance use or source-normative gate classification:")
        for item in missing:
            print(f"  - {item}")
        return 1
    print(f"OK: {checked} library exports exercised; {source_normative} gate-heavy exports source-normative")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Compare two PeTTa observation JSON files."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path


VAR_TOKEN = re.compile(r"(?<![A-Za-z0-9_$])\$_[0-9]*(?![A-Za-z0-9_])")


def norm(x: str) -> str:
    mapping: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        token = match.group(0)
        if token not in mapping:
            mapping[token] = f"$_{len(mapping)}"
        return mapping[token]

    out: list[str] = []
    i = 0
    quote: str | None = None
    while i < len(x):
        ch = x[i]
        if quote:
            out.append(ch)
            if quote == "'" and ch == "'" and i + 1 < len(x) and x[i + 1] == "'":
                out.append(x[i + 1])
                i += 2
                continue
            if quote == '"' and ch == "\\" and i + 1 < len(x):
                out.append(x[i + 1])
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in {"'", '"'}:
            quote = ch
            out.append(ch)
            i += 1
            continue
        match = VAR_TOKEN.match(x, i)
        if match:
            out.append(replace(match))
            i = match.end()
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def normalize_results(values: list[str], order_significant: bool, alpha_equivalent: bool) -> object:
    normalized = [norm(x) if alpha_equivalent else x for x in values]
    if order_significant:
        return normalized
    return Counter(normalized)


def normalize_effects(values: list[object], order_significant: bool) -> object:
    normalized: list[str] = []
    for value in values:
        if isinstance(value, dict):
            event = {
                "kind": value.get("kind"),
                "scope": value.get("scope"),
                "target": value.get("target"),
                "payload": value.get("payload"),
            }
            if order_significant:
                event["index"] = value.get("index")
            normalized.append(json.dumps(event, sort_keys=True, separators=(",", ":")))
        else:
            normalized.append(json.dumps(value, sort_keys=True, separators=(",", ":")))
    if order_significant:
        return normalized
    return Counter(normalized)


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: compare_observations.py ACTUAL.json EXPECTED.json", file=sys.stderr)
        return 2
    a = json.loads(Path(sys.argv[1]).read_text())
    b = json.loads(Path(sys.argv[2]).read_text())
    order = bool(b.get("order_significant", True))
    alpha = bool(b.get("alpha_equivalent", True))
    fields = ["exit_code", "stdout", "stderr", "timed_out", "exceptions"]
    mismatches: list[str] = []
    if normalize_results(a.get("results", []), order, alpha) != normalize_results(b.get("results", []), order, alpha):
        mismatches.append("results")
    for field in fields:
        if a.get(field) != b.get(field):
            mismatches.append(field)
    effect_order = bool(b.get("effect_order_significant", True))
    if normalize_effects(a.get("side_effects", []), effect_order) != normalize_effects(b.get("side_effects", []), effect_order):
        mismatches.append("side_effects")
    ok = not mismatches
    print("PASS" if ok else "FAIL")
    if not ok:
        print(f"mismatches: {', '.join(mismatches)}")
        for field in ["results"] + fields + ["side_effects"]:
            print(f"actual {field}: {a.get(field)}")
            print(f"expected {field}: {b.get(field)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

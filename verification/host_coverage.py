#!/usr/bin/env python3
"""Verify that PeTTa-used SWI primitives are covered by host semantics."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from generate_inventory import HOST_PRIMITIVES, ROOT, host_primitive_candidates, host_primitive_inventory

COVERAGE_FILES = [
    ROOT / "spec" / "15-swi-host-semantics.md",
    ROOT / "spec" / "16-effects-isolation-concurrency.md",
    ROOT / "spec" / "17-janus-python-semantics.md",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    used = {primitive for primitive, _, _ in host_primitive_inventory()}
    candidates = set(host_primitive_candidates())
    unclassified = sorted(candidates - set(HOST_PRIMITIVES))
    if unclassified:
        print("Host primitive candidate extraction found unclassified calls:")
        for primitive in unclassified:
            print(f"  - {primitive}")
        return 1
    unexpected = sorted(used - set(HOST_PRIMITIVES))
    if unexpected:
        print("Host primitive extraction produced primitives outside HOST_PRIMITIVES:")
        for primitive in unexpected:
            print(f"  - {primitive}")
        return 1

    spec_text = "\n".join(path.read_text() for path in COVERAGE_FILES)
    missing = sorted(primitive for primitive in used if primitive not in spec_text)
    if missing:
        print("Host primitives missing from normative host semantics:")
        for primitive in missing:
            print(f"  - {primitive}")
        return 1

    generated = ROOT / "spec" / "generated" / "host-primitives.md"
    if args.check and not generated.exists():
        print("Missing generated host primitive inventory")
        return 1

    print(f"OK: {len(used)} PeTTa-used host primitives are covered")
    return 0


if __name__ == "__main__":
    sys.exit(main())

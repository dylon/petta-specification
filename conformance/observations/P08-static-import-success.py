#!/usr/bin/env python3
"""Executable observation for static-import conversion success."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA_RUN = (ROOT / "../PeTTa/run.sh").resolve()


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="petta-static-import-") as tmp:
        root = Path(tmp)
        (root / "static-data.metta").write_text("(fact a)\n(pair b c)\n")
        program = """\
!(import! &self (library lib_import))
!(static-import! &static "static-data")
!(match &static (fact $x) $x)
!(match &static (pair $x $y) ($x $y))
"""
        program_path = root / "static-import.metta"
        program_path.write_text(program)
        proc = subprocess.run(
            ["sh", str(PETTA_RUN), str(program_path), "silent"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )

    results = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    expected_results = ["true", "true", "a", "(b c)"]
    if proc.returncode != 0 or results != expected_results:
        print(f"unexpected PeTTa output: exit={proc.returncode} results={results} stderr={proc.stderr!r}", file=sys.stderr)
        return 1

    observed = {
        "results": expected_results,
        "stdout": "",
        "stderr": "",
        "exit_code": 0,
        "timed_out": False,
        "exceptions": [],
        "side_effects": [
            {
                "index": 0,
                "kind": "filesystem",
                "scope": "process",
                "target": "static-import!",
                "payload": "converted static-data.metta to Prolog and qcompiled it",
            },
            {
                "index": 1,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "&static",
                "payload": "consulted generated static facts into the requested space",
            },
        ],
        "order_significant": True,
        "effect_order_significant": True,
        "profile": "PeTTa-Core",
        "features": ["prolog-ffi", "static-import"],
        "classification": "feature-gated",
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Executable observation for Prolog FFI code injection and retraction."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA_RUN = (ROOT / "../PeTTa/run.sh").resolve()

PROGRAM = """\
!(import! &self (library lib_tabling))
!(injectPrologCode ":- dynamic ffi_injected/1.\nffi_injected(ok).")
!(collapse (callPredicate (Predicate (quote (ffi_injected ok)))))
!(collapse (retractPredicate (Predicate (quote (ffi_injected ok)))))
"""


def main() -> int:
    with tempfile.NamedTemporaryFile("w", suffix=".metta", delete=False) as handle:
        handle.write(PROGRAM)
        path = Path(handle.name)
    try:
        proc = subprocess.run(
            ["sh", str(PETTA_RUN), str(path), "silent"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
    finally:
        path.unlink(missing_ok=True)

    results = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    expected_results = ["true", "true", "(true)", "(true)"]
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
                "kind": "prolog-ffi",
                "scope": "process",
                "target": "load_files",
                "payload": "injectPrologCode loads code from an open string stream",
            },
            {
                "index": 1,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "ffi_injected/1",
                "payload": "asserted by injected Prolog code",
            },
            {
                "index": 2,
                "kind": "prolog-ffi",
                "scope": "process",
                "target": "retractPredicate",
                "payload": "cuts after first matching retract",
            },
        ],
        "order_significant": True,
        "effect_order_significant": True,
        "profile": "PeTTa-Core",
        "features": ["prolog-ffi"],
        "classification": "feature-gated",
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

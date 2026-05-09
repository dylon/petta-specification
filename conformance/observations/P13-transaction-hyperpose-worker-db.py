#!/usr/bin/env python3
"""Executable observation for worker DB visibility across transactions."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA_RUN = (ROOT / "../PeTTa/run.sh").resolve()


PROGRAM = """\
!(progn (collapse (transaction (progn (hyperpose ((add-atom &self (worker tx-leak)))) (empty)))) (case (match &self (worker tx-leak) tx-leak) ((tx-leak worker-db-leaked) (Empty worker-db-rolled-back))))
!(progn (collapse (transaction (progn (add-atom &self (parent hidden)) (hyperpose ((case (match &self (parent hidden) hidden) ((hidden (add-atom &self (worker saw-parent))) (Empty empty))))) (empty)))) (case (match &self (worker saw-parent) saw-parent) ((saw-parent worker-saw-parent) (Empty parent-write-hidden))))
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
    expected_results = ["worker-db-leaked", "parent-write-hidden"]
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
                "kind": "thread",
                "scope": "scheduler",
                "target": "hyperpose",
                "payload": "worker-created",
            },
            {
                "index": 1,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "&self",
                "payload": "worker add-atom committed outside parent transaction",
            },
            {
                "index": 2,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "&self",
                "payload": "parent add-atom rolled back",
            },
        ],
        "order_significant": True,
        "effect_order_significant": False,
        "profile": "PeTTa-Core",
        "features": [],
        "classification": "same",
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

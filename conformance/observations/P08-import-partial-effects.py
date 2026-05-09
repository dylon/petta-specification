#!/usr/bin/env python3
"""Executable observation for import! partial effects after failed Python import."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA_RUN = (ROOT / "../PeTTa/run.sh").resolve()


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="petta-import-partial-") as tmp:
        root = Path(tmp)
        (root / "bad_import.py").write_text("raise RuntimeError('intentional import failure')\n")
        (root / "partial_effect_ok.py").write_text("def value():\n    return 'partial-effect-visible'\n")
        program = """\
!(case (import! &self "bad_import.py") ((true import-succeeded) (Empty import-failed-after-partial-effect)))
!(py-call ("partial_effect_ok.value"))
"""
        program_path = root / "partial-import.metta"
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
    expected_results = ["import-failed-after-partial-effect", "partial-effect-visible"]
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
                "target": "import!",
                "payload": "file resolution and prefix forms may run before failure",
            },
            {
                "index": 1,
                "kind": "janus",
                "scope": "process",
                "target": "sys.path",
                "payload": "python import appends directory before importing module",
            },
        ],
        "order_significant": True,
        "effect_order_significant": True,
        "profile": "PeTTa-Core",
        "features": ["python-ffi"],
        "classification": "feature-gated",
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Executable observation for the PeTTa Python wrapper API."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA = (ROOT / "../PeTTa").resolve()
sys.path.insert(0, str(PETTA / "python"))


def ensure_janus_available() -> int:
    try:
        import janus_swi as janus
    except ModuleNotFoundError:
        print(
            "missing janus_swi; run `python3 verification/setup_petta_python_env.py` "
            "and rerun with the venv Python",
            file=sys.stderr,
        )
        return 2
    try:
        result = janus.query_once("true")
    except Exception as exc:
        print(f"janus_swi cannot run Prolog queries: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    if not result or result.get("truth") is not True:
        print(f"janus_swi query sanity check returned unexpected result: {result!r}", file=sys.stderr)
        return 2
    return 0


def main() -> int:
    janus_status = ensure_janus_available()
    if janus_status:
        return janus_status

    from petta import PeTTa

    runner = PeTTa(verbose=False, petta_path=str(PETTA))
    with tempfile.NamedTemporaryFile("w", suffix=".metta", delete=False) as handle:
        handle.write("!(+ 1 2)\n")
        path = Path(handle.name)
    try:
        first = runner.load_metta_file(str(path))
    finally:
        path.unlink(missing_ok=True)
    runner.process_metta_string("!(change-state! pywrap persisted)")
    second = runner.process_metta_string("!(get-state pywrap)")

    observed = {
        "results": [str(x) for x in first + second],
        "stdout": "",
        "stderr": "",
        "exit_code": 0,
        "timed_out": False,
        "exceptions": [],
        "side_effects": [
            {
                "index": 0,
                "kind": "janus",
                "scope": "process",
                "target": "python/petta.py",
                "payload": "consults src/main.pl and python/helper.pl once",
            },
            {
                "index": 1,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "working_dir/1",
                "payload": "load_metta_file replaces working directory facts",
            },
            {
                "index": 2,
                "kind": "janus",
                "scope": "process",
                "target": "run_metta_helper",
                "payload": "raw single-quoted argument interpolation",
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

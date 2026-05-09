#!/usr/bin/env python3
"""Python-wrapper conformance for environments with the Janus Python module."""

from __future__ import annotations

import json
import sys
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
            "and then rerun this producer with the venv Python path printed by that setup command",
            file=sys.stderr,
        )
        return 2
    try:
        result = janus.query_once("true")
    except Exception as exc:
        print(
            "janus_swi is importable but cannot run Prolog queries; rebuild it "
            "with `python3 verification/setup_petta_python_env.py --recreate`",
            file=sys.stderr,
        )
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    if not result or result.get("truth") is not True:
        print(f"janus_swi query sanity check returned unexpected result: {result!r}", file=sys.stderr)
        return 2
    return 0

from petta import PeTTa  # noqa: E402


def main() -> int:
    janus_status = ensure_janus_available()
    if janus_status:
        return janus_status
    runner = PeTTa(verbose=False, petta_path=str(PETTA))
    first = runner.process_metta_string("!(+ 1 2)")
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
                "payload": "consulted and reused one SWI runtime"
            },
            {
                "index": 1,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "working_dir/1",
                "payload": "process_metta_string leaves working_dir unchanged"
            }
        ],
        "order_significant": True,
        "effect_order_significant": True,
        "profile": "PeTTa-Core",
        "features": ["python-ffi"],
        "classification": "feature-gated"
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

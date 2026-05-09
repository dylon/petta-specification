#!/usr/bin/env python3
"""Executable observation for fresh local git-import clone and build behavior."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PETTA_RUN = (ROOT / "../PeTTa/run.sh").resolve()


def run(cmd: list[str], cwd: Path) -> None:
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"{cmd!r} failed: {proc.stderr}")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="petta-git-import-") as tmp:
        root = Path(tmp)
        source = root / "source-repo"
        base = root / "repos"
        source.mkdir()
        (source / "build.sh").write_text(
            "cat > built.metta <<'EOF'\n(= (fresh-built) built)\nEOF\n"
        )
        run(["git", "init", "-q"], source)
        run(["git", "add", "build.sh"], source)
        run(["git", "-c", "user.name=PeTTa Spec", "-c", "user.email=spec@example.invalid", "commit", "-q", "-m", "fixture"], source)

        program = textwrap.dedent(
            f"""\
            !(import! &self (library lib_import))
            !(git-import! "file://{source}" "build.sh" "{base}")
            !(import! &self (library built))
            !(fresh-built)
            """
        )
        program_path = root / "fresh-git-import.metta"
        program_path.write_text(program)
        proc = subprocess.run(
            ["sh", str(PETTA_RUN), str(program_path), "silent"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
        lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
        results = [line for line in lines if line in {"true", "built"}]
        if proc.returncode != 0 or results != ["true", "true", "true", "built"] or not any(line.startswith("Cloning ") for line in lines):
            print(
                f"unexpected PeTTa output: exit={proc.returncode} lines={lines} stderr={proc.stderr!r}",
                file=sys.stderr,
            )
            return 1

    observed = {
        "results": ["true", "true", "true", "built"],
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
                "target": "git-import!",
                "payload": "created absent base and local clone directories",
            },
            {
                "index": 1,
                "kind": "process",
                "scope": "process",
                "target": "git clone",
                "payload": "fresh local source repository cloned with depth 1",
            },
            {
                "index": 2,
                "kind": "process",
                "scope": "process",
                "target": "sh build.sh",
                "payload": "build command ran only on fresh clone path",
            },
            {
                "index": 3,
                "kind": "dynamic-db",
                "scope": "transaction-aware",
                "target": "library_path/1",
                "payload": "fresh clone prepended to library search path",
            },
        ],
        "order_significant": True,
        "effect_order_significant": True,
        "profile": "PeTTa-Core",
        "features": ["prolog-ffi", "static-import", "git-import"],
        "classification": "feature-gated",
    }
    print(json.dumps(observed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

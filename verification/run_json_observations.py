#!/usr/bin/env python3
"""Run JSON observation producer fixtures and compare expected observations."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from compare_observations import main as compare_main

ROOT = Path(__file__).resolve().parents[1]


def producer_for(expected: Path) -> Path | None:
    stem = expected.name.removesuffix(".expected.json")
    for suffix in (".py", ".sh"):
        candidate = expected.with_name(stem + suffix)
        if candidate.exists():
            return candidate
    return None


def run_producer(producer: Path, timeout: int) -> tuple[int, str, str, bool]:
    if producer.suffix == ".py":
        cmd = [sys.executable, str(producer)]
    else:
        cmd = [str(producer)]
    try:
        proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=timeout, check=False)
        return proc.returncode, proc.stdout, proc.stderr, False
    except subprocess.TimeoutExpired as exc:
        return -1, exc.stdout or "", exc.stderr or "", True


def compare_files(actual: Path, expected: Path) -> int:
    old_argv = sys.argv[:]
    try:
        sys.argv = ["compare_observations.py", str(actual), str(expected)]
        return compare_main()
    finally:
        sys.argv = old_argv


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--conformance-dir", default=str(ROOT / "conformance"))
    parser.add_argument("--features", default="")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument(
        "--require-producers",
        action="store_true",
        help="fail when an enabled expected JSON fixture has no .py or .sh producer",
    )
    args = parser.parse_args()

    features = {x for x in args.features.split(",") if x}
    root = Path(args.conformance_dir).resolve()
    passed = failed = skipped = 0
    for expected in sorted(root.rglob("*.expected.json")):
        expected_data = json.loads(expected.read_text())
        required_features = set(expected_data.get("features", []))
        if required_features - features:
            skipped += 1
            continue
        producer = producer_for(expected)
        if producer is None:
            if args.require_producers:
                failed += 1
                print(f"FAIL: {expected.relative_to(ROOT)} has no .py or .sh producer")
            else:
                skipped += 1
            continue
        exit_code, stdout, stderr, timed_out = run_producer(producer, args.timeout)
        if timed_out or exit_code != 0:
            failed += 1
            print(f"FAIL: {producer.relative_to(ROOT)} exited {exit_code} timed_out={timed_out}")
            if stderr:
                print(stderr)
            continue
        try:
            json.loads(stdout)
        except json.JSONDecodeError as exc:
            failed += 1
            print(f"FAIL: {producer.relative_to(ROOT)} emitted invalid JSON: {exc}")
            if stderr:
                print(stderr)
            continue
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".json") as handle:
            handle.write(stdout)
            actual_path = Path(handle.name)
        try:
            cmp_code = compare_files(actual_path, expected)
        finally:
            os.unlink(actual_path)
        if cmp_code == 0:
            passed += 1
        else:
            failed += 1
            print(f"FAIL: {producer.relative_to(ROOT)} did not match {expected.relative_to(ROOT)}")

    print(f"JSON observation conformance: {passed} passed, {failed} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Run PeTTa conformance tests.

The expected files are a deliberately small YAML subset parsed by this script:
top-level scalars, top-level string lists, and booleans.
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VALID_CLASSIFICATIONS = {
    "same",
    "petta-semantic-difference",
    "he-compat-library-gap",
    "feature-gated",
    "host-dependent",
    "host-scheduler-dependent",
}

VALID_PROFILES = {"PeTTa-Kernel", "PeTTa-Core", "PeTTa-HE-Compat"}

VALID_FEATURES = {
    "python-ffi",
    "prolog-ffi",
    "static-import",
    "git-import",
    "mork",
    "mm2",
    "spaces-extra",
    "vector",
    "combinatorics",
    "datastructures",
    "roman",
    "patrick",
    "faiss",
    "pln",
    "nars",
    "llm",
}

EXPECTED_KEYS = {
    "results",
    "stdout_contains",
    "stderr_contains",
    "stderr_empty",
    "exit_code",
    "order_significant",
    "alpha_equivalent",
    "profile",
    "features",
    "classification",
}


def parse_expected(path: Path) -> dict:
    data: dict[str, object] = {}
    current_key: str | None = None
    current_list: list[str] | None = None
    for raw in path.read_text().splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith("  - ") and current_key is not None and current_list is not None:
            item = stripped[2:].strip()
            if item.startswith('"') and item.endswith('"'):
                item = item[1:-1]
            current_list.append(item)
            continue
        current_key = None
        current_list = None
        if ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        value = value.strip()
        if value == "[]":
            data[key] = []
        elif value == "":
            current_key = key
            current_list = []
            data[key] = current_list
        elif value in {"true", "false"}:
            data[key] = value == "true"
        elif value.startswith('"') and value.endswith('"'):
            data[key] = value[1:-1]
        else:
            try:
                data[key] = int(value)
            except ValueError:
                data[key] = value
    return data


VAR_TOKEN = re.compile(r"(?<![A-Za-z0-9_$])\$_[0-9]*(?![A-Za-z0-9_])")


def normalize_vars_preserving_sharing(text: str) -> str:
    mapping: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        token = match.group(0)
        if token not in mapping:
            mapping[token] = f"$_{len(mapping)}"
        return mapping[token]

    out: list[str] = []
    i = 0
    quote: str | None = None
    while i < len(text):
        ch = text[i]
        if quote:
            out.append(ch)
            if quote == "'" and ch == "'" and i + 1 < len(text) and text[i + 1] == "'":
                out.append(text[i + 1])
                i += 2
                continue
            if quote == '"' and ch == "\\" and i + 1 < len(text):
                out.append(text[i + 1])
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
        match = VAR_TOKEN.match(text, i)
        if match:
            out.append(replace(match))
            i = match.end()
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def compare_results(actual: list[str], expected: list[str], order: bool, alpha: bool) -> bool:
    if alpha:
        actual = [normalize_vars_preserving_sharing(x) for x in actual]
        expected = [normalize_vars_preserving_sharing(x) for x in expected]
    if order:
        return actual == expected
    return Counter(actual) == Counter(expected)


def contains_all(haystack: str, needles: list[str]) -> bool:
    return all(needle in haystack for needle in needles)


def validate_expected(expected: dict) -> list[str]:
    errors: list[str] = []
    extra_keys = sorted(set(expected) - EXPECTED_KEYS)
    if extra_keys:
        errors.append(f"unexpected keys: {extra_keys}")
    if "profile" not in expected:
        errors.append("missing profile")
    elif not isinstance(expected["profile"], str):
        errors.append("profile must be a string")
    elif expected["profile"] not in VALID_PROFILES:
        errors.append(f"invalid profile={expected['profile']!r}")
    classification = expected.get("classification")
    if classification not in VALID_CLASSIFICATIONS:
        errors.append(f"invalid classification={classification!r}")
    for key in ("stdout_contains", "stderr_contains", "features", "results"):
        if key in expected and not isinstance(expected[key], list):
            errors.append(f"{key} must be a list")
    for key in ("stdout_contains", "stderr_contains", "features", "results"):
        if isinstance(expected.get(key), list):
            for idx, value in enumerate(expected[key]):
                if not isinstance(value, str):
                    errors.append(f"{key}[{idx}] must be a string")
    if isinstance(expected.get("features"), list):
        extra_features = sorted({feature for feature in expected["features"] if isinstance(feature, str)} - VALID_FEATURES)
        if extra_features:
            errors.append(f"features contain invalid values: {extra_features}")
    if "side_effects" in expected:
        errors.append("side_effects is not comparable by the CLI harness; use JSON observations")
    if "exit_code" in expected and not isinstance(expected["exit_code"], int):
        errors.append("exit_code must be an integer")
    for key in ("order_significant", "alpha_equivalent"):
        if key in expected and not isinstance(expected[key], bool):
            errors.append(f"{key} must be a boolean")
    if "stderr_empty" in expected and not isinstance(expected["stderr_empty"], bool):
        errors.append("stderr_empty must be a boolean")
    return errors


def run_one(petta_cmd: list[str], test_file: Path, timeout: int, silent_arg: str | None) -> dict:
    cmd = petta_cmd + [str(test_file)]
    if silent_arg:
        cmd.append(silent_arg)
    try:
        proc = subprocess.run(
            cmd,
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        result_lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
        return {
            "results": result_lines,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "exit_code": proc.returncode,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "results": [],
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
            "exit_code": -1,
            "timed_out": True,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--petta", required=True, help="Path to PeTTa run.sh or command string")
    parser.add_argument("--conformance-dir", required=True)
    parser.add_argument("--features", default="")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--silent-arg", default="silent", help="Argument passed to PeTTa to suppress compilation traces")
    parser.add_argument("--json-report")
    args = parser.parse_args()

    features = {x for x in args.features.split(",") if x}
    petta_cmd = shlex.split(args.petta)
    if petta_cmd:
        first = Path(petta_cmd[0])
        if not first.is_absolute() and ("/" in petta_cmd[0] or petta_cmd[0].endswith(".sh")):
            petta_cmd[0] = str((ROOT / first).resolve())
    if len(petta_cmd) == 1 and petta_cmd[0].endswith(".sh"):
        petta_cmd = ["sh", petta_cmd[0]]
    conf_dir = Path(args.conformance_dir)
    if not conf_dir.is_absolute():
        conf_dir = (ROOT / conf_dir).resolve()
    results = []
    passed = failed = skipped = 0

    for test_file in sorted(conf_dir.rglob("*.metta")):
        expected_file = test_file.with_suffix(".expected.yaml")
        if not expected_file.exists():
            continue
        expected = parse_expected(expected_file)
        schema_errors = validate_expected(expected)
        if schema_errors:
            failed += 1
            results.append({"test": test_file.name, "status": "fail", "reason": "; ".join(schema_errors)})
            continue
        required_features = set(expected.get("features", []))
        if required_features - features:
            skipped += 1
            results.append({"test": test_file.name, "status": "skip", "reason": "missing feature"})
            continue

        actual = run_one(petta_cmd, test_file, args.timeout, args.silent_arg or None)
        exp_results = list(expected.get("results", []))
        exp_stdout = list(expected.get("stdout_contains", []))
        exp_stderr = list(expected.get("stderr_contains", []))
        stderr_empty = bool(expected.get("stderr_empty", True))
        order = bool(expected.get("order_significant", True))
        alpha = bool(expected.get("alpha_equivalent", True))
        exp_exit = int(expected.get("exit_code", 0))
        ok = (
            actual["exit_code"] == exp_exit
            and not actual["timed_out"]
            and compare_results(list(actual["results"]), exp_results, order, alpha)
            and contains_all(str(actual["stdout"]), exp_stdout)
            and contains_all(str(actual["stderr"]), exp_stderr)
            and (not stderr_empty or str(actual["stderr"]) == "")
        )
        if ok:
            passed += 1
            status = "pass"
            reason = ""
        else:
            failed += 1
            status = "fail"
            reason = (
                f"expected results={exp_results} stdout_contains={exp_stdout} "
                f"stderr_contains={exp_stderr} stderr_empty={stderr_empty} exit={exp_exit}; got "
                f"results={actual['results']} exit={actual['exit_code']} stderr={actual['stderr']!r}"
            )
        results.append({"test": test_file.name, "status": status, "reason": reason})

    report = {"passed": passed, "failed": failed, "skipped": skipped, "results": results}
    print(f"PeTTa conformance: {passed} passed, {failed} failed, {skipped} skipped")
    for item in results:
        if item["status"] != "pass":
            print(f"{item['status'].upper()}: {item['test']} {item['reason']}")
    if args.json_report:
        Path(args.json_report).write_text(json.dumps(report, indent=2) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

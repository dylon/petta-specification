#!/usr/bin/env python3
"""Validate JSON observation fixtures for alternative-implementation conformance."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "conformance"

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

VALID_EVENT_KINDS = {
    "stdout",
    "stderr",
    "stdin",
    "halt",
    "dynamic-db",
    "nb-store",
    "filesystem",
    "process",
    "random",
    "time",
    "prolog-ffi",
    "janus",
    "thread",
}

VALID_EVENT_SCOPES = {"process", "transaction-aware", "scheduler", "thread-local"}

REQUIRED_FIELDS = {
    "results": list,
    "stdout": str,
    "stderr": str,
    "exit_code": int,
    "timed_out": bool,
    "exceptions": list,
    "side_effects": list,
}

OPTIONAL_FIELDS = {
    "order_significant": bool,
    "effect_order_significant": bool,
    "alpha_equivalent": bool,
    "profile": str,
    "features": list,
    "classification": str,
}

EVENT_FIELDS = {"index", "kind", "scope", "target", "payload"}
EVENT_SCOPE_BY_KIND = {
    "stdout": "process",
    "stderr": "process",
    "stdin": "process",
    "halt": "process",
    "dynamic-db": "transaction-aware",
    "nb-store": "thread-local",
    "filesystem": "process",
    "process": "process",
    "random": "process",
    "time": "process",
    "prolog-ffi": "process",
    "janus": "process",
    "thread": "scheduler",
}


def validate_one(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        return [f"invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return ["root must be an object"]
    for field, typ in REQUIRED_FIELDS.items():
        if field not in data:
            errors.append(f"missing {field}")
        elif not isinstance(data[field], typ):
            errors.append(f"{field} must be {typ.__name__}")
    for field, value in data.items():
        if field in REQUIRED_FIELDS or field in OPTIONAL_FIELDS:
            expected_type = REQUIRED_FIELDS.get(field) or OPTIONAL_FIELDS[field]
            if not isinstance(value, expected_type):
                errors.append(f"{field} must be {expected_type.__name__}")
        elif field.startswith("_"):
            continue
        else:
            errors.append(f"unexpected field {field}")
    for idx, event in enumerate(data.get("side_effects", [])):
        if not isinstance(event, dict):
            errors.append(f"side_effects[{idx}] must be an object")
            continue
        extra = set(event) - EVENT_FIELDS
        if extra:
            errors.append(f"side_effects[{idx}] unexpected fields: {', '.join(sorted(extra))}")
        missing = EVENT_FIELDS - set(event)
        if missing:
            errors.append(f"side_effects[{idx}] missing {', '.join(sorted(missing))}")
        if "index" in event and not isinstance(event["index"], int):
            errors.append(f"side_effects[{idx}].index must be int")
        for field in EVENT_FIELDS - {"index"}:
            if field in event and not isinstance(event[field], str):
                errors.append(f"side_effects[{idx}].{field} must be string")
        if event.get("kind") not in VALID_EVENT_KINDS:
            errors.append(f"side_effects[{idx}].kind is invalid: {event.get('kind')!r}")
        if event.get("scope") not in VALID_EVENT_SCOPES:
            errors.append(f"side_effects[{idx}].scope is invalid: {event.get('scope')!r}")
        expected_scope = EVENT_SCOPE_BY_KIND.get(event.get("kind"))
        if expected_scope and event.get("scope") != expected_scope:
            errors.append(
                f"side_effects[{idx}].scope must be {expected_scope!r} for kind {event.get('kind')!r}"
            )
    if data.get("profile") is not None and data.get("profile") not in VALID_PROFILES:
        errors.append(f"profile is invalid: {data.get('profile')!r}")
    if data.get("classification") is not None and data.get("classification") not in VALID_CLASSIFICATIONS:
        errors.append(f"classification is invalid: {data.get('classification')!r}")
    features = data.get("features", [])
    if isinstance(features, list):
        for idx, feature in enumerate(features):
            if not isinstance(feature, str):
                errors.append(f"features[{idx}] must be string")
        extra = sorted({feature for feature in features if isinstance(feature, str)} - VALID_FEATURES)
        if extra:
            errors.append(f"features contain invalid values: {extra}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", default=str(DEFAULT_DIR))
    args = parser.parse_args()

    root = Path(args.dir)
    paths = sorted(root.rglob("*.expected.json")) if root.exists() else []
    failed = False
    for path in paths:
        errors = validate_one(path)
        if errors:
            failed = True
            print(f"FAIL: {path.relative_to(ROOT)}")
            for error in errors:
                print(f"  - {error}")
    if failed:
        return 1
    print(f"OK: {len(paths)} observation fixtures are valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())

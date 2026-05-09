#!/usr/bin/env python3
"""Validate PeTTa conformance profiles, expected YAML, and feature gates."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from generate_inventory import (
    PETTA,
    library_gate,
    metta_head,
    parse_metta_forms,
    registered_symbols,
    strip_metta_comments_raw_quotes,
)
from run_petta_conformance import VALID_CLASSIFICATIONS, parse_expected


ROOT = Path(__file__).resolve().parents[1]
PROFILE_DIR = ROOT / "conformance" / "profiles"
CONFORMANCE_DIR = ROOT / "conformance"
SOURCE_COMMIT = "16e92b4ed44be144148de1c810155b9d03e57427"
REQUIRED = {"implementation", "profile", "source_commit", "features", "expected_failures"}
PROFILES = {"PeTTa-Kernel", "PeTTa-Core", "PeTTa-HE-Compat"}
FEATURES = {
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

GATED_SYMBOLS = {
    "py-call": "python-ffi",
    "import_prolog_function": "prolog-ffi",
    "Predicate": "prolog-ffi",
    "callPredicate": "prolog-ffi",
    "assertaPredicate": "prolog-ffi",
    "assertzPredicate": "prolog-ffi",
    "retractPredicate": "prolog-ffi",
    "translatePredicate": "prolog-ffi",
    "static-import!": "static-import",
    "git-import!": "git-import",
    "use-module!": "prolog-ffi",
    "consult_file": "prolog-ffi",
    "use_module_file": "prolog-ffi",
    "injectPrologCode": "prolog-ffi",
    "tabled": "prolog-ffi",
}

TOKEN_CHARS = r"A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\"
LIBRARY_REF = re.compile(r"(?<![A-Za-z0-9_])library\s+([^\s()]+)")


def parse_manifest(path: Path) -> dict[str, object]:
    data: dict[str, object] = {}
    current_key: str | None = None
    current_list: list[str] | None = None
    for raw in path.read_text().splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith("  - ") and current_key is not None and current_list is not None:
            current_list.append(stripped[2:].strip())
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
        else:
            data[key] = value.strip('"')
    return data


def uses_symbol(symbol: str, text: str) -> bool:
    text = strip_metta_comments_raw_quotes(text)
    pattern = re.compile(rf"(?<![{TOKEN_CHARS}]){re.escape(symbol)}(?![{TOKEN_CHARS}])")
    return bool(pattern.search(text))


def gate_requirements(gate: str) -> tuple[set[str], set[str]]:
    if gate == "library-specific":
        return set(), set()
    if gate == "PeTTa-Core when imported":
        return set(), {"PeTTa-Core", "PeTTa-HE-Compat"}
    required_features: set[str] = set()
    required_profiles: set[str] = set()
    for part in re.split(r"/", gate):
        if part in FEATURES:
            required_features.add(part)
        elif part in PROFILES:
            required_profiles.add(part)
        elif part:
            required_features.add(part)
    return required_features, required_profiles


def library_filename(ref: str) -> str:
    name = ref.strip('"')
    if name.endswith((".metta", ".pl", ".py")):
        return name
    return f"{name}.metta"


def import_targets(form: object) -> list[object]:
    targets: list[object] = []
    if not isinstance(form, list):
        return targets
    if metta_head(form) == "import!" and len(form) >= 3:
        targets.append(form[2])
    for child in form:
        targets.extend(import_targets(child))
    return targets


def unquote_token(value: str) -> str:
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        return value[1:-1]
    return value


def direct_import_gate(target: object) -> tuple[str | None, set[str], set[str]]:
    if isinstance(target, list) and metta_head(target) == "library" and len(target) >= 2:
        lib = library_filename(str(target[1]))
        required_features, required_profiles = gate_requirements(library_gate(lib))
        return lib, required_features, required_profiles
    if not isinstance(target, str):
        return None, set(), set()
    name = unquote_token(target)
    if name.endswith(".py"):
        return name, {"python-ffi"}, set()
    basename = Path(name).name
    if (PETTA / "lib" / basename).exists():
        required_features, required_profiles = gate_requirements(library_gate(basename))
        return basename, required_features, required_profiles
    if not basename.endswith((".metta", ".pl", ".py")) and (PETTA / "lib" / f"{basename}.metta").exists():
        lib = f"{basename}.metta"
        required_features, required_profiles = gate_requirements(library_gate(lib))
        return lib, required_features, required_profiles
    return None, set(), set()


def main() -> int:
    errors: list[str] = []
    for path in sorted(PROFILE_DIR.glob("*.yaml")):
        data = parse_manifest(path)
        keys = set(data)
        missing = REQUIRED - keys
        if missing:
            errors.append(f"{path.relative_to(ROOT)} missing {sorted(missing)}")
        if data.get("implementation") != "PeTTa":
            errors.append(f"{path.relative_to(ROOT)} implementation must be PeTTa")
        if data.get("profile") not in PROFILES:
            errors.append(f"{path.relative_to(ROOT)} has invalid profile {data.get('profile')!r}")
        if data.get("source_commit") != SOURCE_COMMIT:
            errors.append(f"{path.relative_to(ROOT)} source_commit must be {SOURCE_COMMIT}")
        features = data.get("features", [])
        if not isinstance(features, list):
            errors.append(f"{path.relative_to(ROOT)} features must be a list")
        else:
            extra = sorted(set(features) - FEATURES)
            if extra:
                errors.append(f"{path.relative_to(ROOT)} has unrecognized features {extra}")

    for expected_file in sorted(CONFORMANCE_DIR.rglob("*.expected.yaml")):
        expected = parse_expected(expected_file)
        rel = expected_file.relative_to(ROOT)
        profile = expected.get("profile")
        if profile not in PROFILES:
            errors.append(f"{rel} has invalid profile {profile!r}")
        classification = expected.get("classification")
        if classification not in VALID_CLASSIFICATIONS:
            errors.append(f"{rel} has invalid classification {classification!r}")
        features = expected.get("features", [])
        if not isinstance(features, list):
            errors.append(f"{rel} features must be a list")
            features = []
        extra_features = sorted(set(features) - FEATURES)
        if extra_features:
            errors.append(f"{rel} has unrecognized features {extra_features}")

        metta_file = expected_file.with_suffix("").with_suffix(".metta")
        text = strip_metta_comments_raw_quotes(metta_file.read_text(errors="replace")) if metta_file.exists() else ""
        if profile == "PeTTa-Kernel":
            used_registered = sorted(symbol for symbol in registered_symbols() if uses_symbol(symbol, text))
            if used_registered:
                errors.append(
                    f"{metta_file.relative_to(ROOT)} is PeTTa-Kernel but uses registered PeTTa symbols {used_registered}"
                )
        for symbol, gate in GATED_SYMBOLS.items():
            if uses_symbol(symbol, text) and gate not in features:
                errors.append(f"{metta_file.relative_to(ROOT)} uses gated `{symbol}` without feature `{gate}`")
        for match in LIBRARY_REF.finditer(text):
            lib = library_filename(match.group(1))
            gate = library_gate(lib)
            required_features, required_profiles = gate_requirements(gate)
            missing_features = sorted(required_features - set(features))
            if missing_features:
                errors.append(
                    f"{metta_file.relative_to(ROOT)} imports `{lib}` without features {missing_features}"
                )
            if required_profiles and profile not in required_profiles:
                errors.append(
                    f"{metta_file.relative_to(ROOT)} imports `{lib}` requiring one of {sorted(required_profiles)}, got {profile!r}"
                )
        if metta_file.exists():
            for form in parse_metta_forms(metta_file.read_text(errors="replace")):
                for target in import_targets(form):
                    imported, required_features, required_profiles = direct_import_gate(target)
                    if not imported:
                        continue
                    missing_features = sorted(required_features - set(features))
                    if missing_features:
                        errors.append(
                            f"{metta_file.relative_to(ROOT)} imports `{imported}` without features {missing_features}"
                        )
                    if required_profiles and profile not in required_profiles:
                        errors.append(
                            f"{metta_file.relative_to(ROOT)} imports `{imported}` requiring one of {sorted(required_profiles)}, got {profile!r}"
                        )

    if errors:
        print("Profile and conformance metadata validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("OK: profile manifests and conformance feature gates are consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())

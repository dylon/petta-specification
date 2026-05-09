#!/usr/bin/env python3
"""Generate and check effect classifications for PeTTa semantic surfaces."""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

from generate_inventory import OUT_DIR, ROOT, library_exports, registered_symbols, special_forms

EFFECTFUL = {
    "add-atom": "dynamic-db/nb-store/compiler",
    "remove-atom": "dynamic-db/nb-store/compiler",
    "get-atoms": "dynamic-db-read",
    "get-metatype": "dynamic-db-read/type-registry",
    "get-mettatype": "dynamic-db-read/type-registry",
    "get-type": "dynamic-db-read/type-registry",
    "match": "dynamic-db-read",
    "import!": "filesystem/dynamic-db/janus/effects-through-loaded-code",
    "py-call": "janus",
    "change-state!": "nb-store",
    "get-state": "nb-store",
    "bind!": "nb-store",
    "println!": "stdout",
    "readln!": "stdin",
    "test": "stdout/halt",
    "assert": "stdout/halt/prolog-call",
    "current-time": "time",
    "format-time": "time",
    "random-int": "random",
    "random-float": "random",
    "transaction": "transaction",
    "with_mutex": "mutex/thread",
    "hyperpose": "thread",
    "trace!": "stdout",
    "translatePredicate": "prolog-ffi",
    "callPredicate": "prolog-ffi",
    "Predicate": "prolog-term-construction",
    "assertaPredicate": "dynamic-db/prolog-ffi",
    "assertzPredicate": "dynamic-db/prolog-ffi",
    "retractPredicate": "dynamic-db/prolog-ffi",
    "import_prolog_function": "dynamic-db/prolog-ffi",
    "add-translator-rule!": "dynamic-db/compiler",
    "remove-translator-rule!": "dynamic-db/compiler",
    "library": "filesystem-path",
    "exists_file": "filesystem",
    "argv": "process",
    "|->": "dynamic-db/compiler/nb-store",
    "foldall": "aggregate",
    "forall": "aggregate",
    "collapse": "aggregate",
    "filter-atom": "effects-through-callback/body",
    "foldl-atom": "effects-through-callback/body",
    "map-atom": "effects-through-callback/body",
    "cut": "choice-control",
    "once": "choice-control",
    "eval": "runtime-translation",
    "reduce": "runtime-dispatch",
    "call": "prolog-call",
    "catch": "exception",
    "case": "effects-through-key/pattern/body",
    "chain": "effects-through-pattern/value/body",
    "prog1": "sequencing/effects-through-subexpressions",
    "progn": "sequencing/effects-through-subexpressions",
    "if": "effects-through-condition/branches",
    "intersection": "stream-rewrite/effects-through-source-streams",
    "let": "effects-through-pattern/value/body",
    "let*": "effects-through-bindings/body",
    "quote": "pure",
    "subtraction": "stream-rewrite/effects-through-source-streams",
    "superpose": "effects-through-branches",
    "union": "stream-rewrite/effects-through-source-streams",
    "unique": "stream-rewrite/effects-through-source-stream",
}

PURE_OR_BRANCH = {
    "!=",
    "%",
    "*",
    "+",
    "-",
    "/",
    "<",
    "<=",
    "=",
    "==",
    "=?",
    "=alpha",
    ">",
    ">=",
    "abs-math",
    "acos-math",
    "alpha-unique-atom",
    "and",
    "append",
    "asin-math",
    "atan-math",
    "car-atom",
    "cdr-atom",
    "ceil-math",
    "cons",
    "cons-atom",
    "cos",
    "cos-math",
    "decons",
    "decons-atom",
    "empty",
    "exclude-item",
    "exp",
    "first",
    "first-from-pair",
    "floor-math",
    "foldl",
    "id",
    "implies",
    "index-atom",
    "intersection-atom",
    "is-expr",
    "is-member",
    "is-space",
    "is-var",
    "isinf-math",
    "isnan-math",
    "last",
    "length",
    "list_to_set",
    "log",
    "log-math",
    "maplist",
    "max",
    "max-atom",
    "member",
    "min",
    "min-atom",
    "msort",
    "not",
    "or",
    "parse",
    "pow-math",
    "repr",
    "repra",
    "reverse",
    "round-math",
    "sealed",
    "second-from-pair",
    "sin",
    "sin-math",
    "size-atom",
    "sort",
    "sort-atom",
    "sqrt",
    "sqrt-math",
    "sread",
    "subtraction-atom",
    "tan-math",
    "trunc-math",
    "union-atom",
    "unique-atom",
    "xor",
}

HOST_PURE_RELATIONAL = {
    "append",
    "atom_chars",
    "atom_concat",
    "copy_term",
    "foldl",
    "last",
    "length",
    "list_to_set",
    "maplist",
    "member",
    "msort",
    "reverse",
    "sort",
    "term_hash",
}

GATE_EFFECTS = {
    "python-ffi": "janus/python",
    "llm/python-ffi": "janus/network/python",
    "prolog-ffi": "prolog-ffi/dynamic-db",
    "static-import/git-import/prolog-ffi": "filesystem/process/network/prolog-ffi",
    "vector": "library-specific",
    "combinatorics": "pure",
    "datastructures": "pure/dynamic-db-through-calls",
    "roman": "pure",
    "patrick": "compiler/dynamic-db-through-calls",
    "mm2": "extension",
    "pln": "pure/dynamic-db-through-calls",
    "nars": "pure/dynamic-db-through-calls",
    "spaces-extra": "dynamic-db-through-calls",
    "PeTTa-HE-Compat": "pure/dynamic-db-through-calls",
    "PeTTa-Core when imported": "type-facts",
}

LIBRARY_EFFECT_OVERRIDES = {
    ("lib_import.metta", "import_prolog_functions_from_file"): "dynamic-db/filesystem/prolog-ffi",
    ("lib_import.metta", "import_prolog_functions_from_module"): "dynamic-db/filesystem/prolog-ffi",
    ("lib_import.pl", "replace_all/4"): "pure",
    ("lib_import.pl", "repo_name_from_git/2"): "pure",
    ("lib_import.pl", "metta_file_to_prolog/3"): "filesystem",
    ("lib_import.pl", "convert_stream/3"): "filesystem",
    ("lib_import.pl", "convert_line/3"): "filesystem",
    ("lib_import.pl", "static-import!/3"): "filesystem/dynamic-db/prolog-ffi",
    ("lib_import.pl", "use-module!/2"): "prolog-ffi/module",
    ("lib_import.pl", "git-import!/2"): "filesystem/process/network/dynamic-db",
    ("lib_import.pl", "git-import!/3"): "filesystem/process/network/dynamic-db",
    ("lib_import.pl", "git-import!/4"): "filesystem/process/network/dynamic-db",
    ("lib_import.pl", "clone_repo/2"): "filesystem/process/network",
    ("lib_import.pl", "run_build_step/2"): "filesystem/process",
    ("lib_llm.metta", "py-eval"): "janus/python-eval",
    ("lib_llm.metta", "py-str"): "janus/python",
    ("lib_llm.metta", "py-str-helper"): "janus/python",
    ("lib_llm.metta", "sread-safe"): "pure/exception",
    ("lib_zar.pl", "get_cmdline_args/1"): "process/argv-read",
    ("lib_zar.pl", "get_cmdline_arg/2"): "process/argv-read",
    ("lib_zar.pl", "cmdline_arg_count/1"): "process/argv-read",
    ("lib_zar.pl", "has_cmdline_args/1"): "process/argv-read",
    ("lib_vector.metta", "random-normal-vector"): "random",
    ("lib_vector.metta", "dot"): "pure",
    ("lib_roman.metta", "traceid"): "stdout-through-trace",
    ("lib_roman.metta", "tracem"): "stdout-through-trace",
    ("lib_llm.py", "openrouter_chat"): "janus/network/python",
    ("lib_llm.py", "openrouter_embed"): "janus/network/python",
}


def effect_for_symbol(symbol: str) -> str:
    if symbol in EFFECTFUL:
        return EFFECTFUL[symbol]
    if symbol.startswith("#"):
        return "clpfd"
    if symbol in HOST_PURE_RELATIONAL:
        return "host-call/pure-relational"
    if symbol in {"concat", "set_hook", "mm2-exec"}:
        return "host-call"
    if symbol in PURE_OR_BRANCH:
        return "pure/branch-or-exception"
    raise KeyError(f"missing effect classification for native symbol {symbol!r}")


def effect_for_library_export(name: str, gate: str, export: str) -> str:
    if (name, export) in LIBRARY_EFFECT_OVERRIDES:
        return LIBRARY_EFFECT_OVERRIDES[(name, export)]
    if gate == "vector":
        return "pure"
    if gate in GATE_EFFECTS:
        return GATE_EFFECTS[gate]
    raise KeyError(f"missing effect classification for library gate {gate!r} in {name}:{export}")


def effect_for_library_file_load(name: str, gate: str) -> str:
    if name == "lib_import.metta":
        return "dynamic-db/filesystem/prolog-ffi"
    if name == "lib_llm.metta":
        return "dynamic-db/janus/python/nb-store"
    if name.endswith(".metta"):
        return "dynamic-db/import-load"
    if name.endswith(".pl"):
        return "prolog-ffi/module-load"
    if name.endswith(".py"):
        return "janus/python-import"
    if gate in GATE_EFFECTS:
        return GATE_EFFECTS[gate]
    raise KeyError(f"missing file-load effect classification for {name} gate {gate!r}")


def html_code(text: str) -> str:
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "&#124;")
    )
    return f"<code>{escaped}</code>"


def render() -> str:
    registered = set(registered_symbols())
    native = sorted(registered | set(special_forms()))
    lines = [
        "# Generated Effect Coverage Matrix",
        "",
        "Source: registered symbols, translator forms, and library exports.",
        "",
        "| Surface | Kind | Effect class |",
        "| --- | --- | --- |",
    ]
    for symbol in native:
        effect = effect_for_symbol(symbol)
        if symbol in registered:
            effect = f"{effect}/nb-store-compiler-probe"
        lines.append(f"| {html_code(symbol)} | native | {effect} |")
    for name, gate, exports in library_exports():
        for export in ["<file-load>"] + exports:
            if export == "<file-load>":
                effect = effect_for_library_file_load(name, gate)
            else:
                effect = effect_for_library_export(name, gate, export)
            lines.append(f"| {html_code(name + ':' + export)} | library | {effect} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    content = render()
    out = OUT_DIR / "effect-coverage.md"
    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out.write_text(content)
        print(f"wrote {out.relative_to(ROOT)}")
        return 0

    if args.check:
        old = out.read_text() if out.exists() else ""
        if old != content:
            print(f"OUTDATED: {out.relative_to(ROOT)}")
            for line in difflib.unified_diff(old.splitlines(), content.splitlines(), fromfile="current", tofile="generated", lineterm=""):
                print(line)
            return 1
        print("OK: effect coverage matrix is current")
        return 0

    print("OK: effect coverage matrix can be generated")
    return 0


if __name__ == "__main__":
    sys.exit(main())

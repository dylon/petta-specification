#!/usr/bin/env python3
"""Generate source-derived PeTTa inventories.

The inventories make the completeness boundary auditable. They are not a
replacement for prose semantics, but they ensure the spec names every source
surface it claims to cover.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PETTA = (ROOT / "../PeTTa").resolve()
OUT_DIR = ROOT / "spec" / "generated"

HOST_PRIMITIVES = [
    "#<",
    "#>",
    "#=",
    "#\\=",
    "absolute_file_name",
    "append",
    "abolish",
    "abs",
    "acos",
    "asserta",
    "assertz",
    "atom",
    "atom_chars",
    "atom_codes",
    "atom_concat",
    "atom_number",
    "atom_string",
    "atomic",
    "atomic_list_concat",
    "atomics_to_string",
    "asin",
    "atan",
    "autoload",
    "blanks",
    "blanks_to_nl",
    "bagof",
    "call",
    "catch",
    "ceil",
    "char_code",
    "clause",
    "close",
    "compound_name_arguments",
    "concurrent_and",
    "consult",
    "compound",
    "copy_term",
    "cos",
    "current_op",
    "current_predicate",
    "current_prolog_flag",
    "cyclic_term",
    "directory_file_path",
    "div",
    "empty_assoc",
    "eos",
    "erase",
    "exclude",
    "ensure_loaded",
    "exists_directory",
    "exists_file",
    "file_base_name",
    "file_directory_name",
    "file_name_extension",
    "findall",
    "flatten",
    "floor",
    "foldall",
    "foldl",
    "forall",
    "format",
    "format_time",
    "functor",
    "get_assoc",
    "get_time",
    "halt",
    "include",
    "initialization",
    "intersection",
    "is",
    "is_list",
    "last",
    "length",
    "listing",
    "list_to_set",
    "load_files",
    "log",
    "make_directory_path",
    "maplist",
    "max_list",
    "member",
    "memberchk",
    "min_list",
    "mod",
    "msort",
    "must_be",
    "nb_delete",
    "nb_getval",
    "nb_setval",
    "nonvar",
    "nth0",
    "number",
    "number_codes",
    "numbervars",
    "once",
    "open",
    "open_string",
    "phrase",
    "portray_clause",
    "process_create",
    "prolog_load_context",
    "put_assoc",
    "py_call",
    "qcompile",
    "random",
    "random_between",
    "read_file_to_string",
    "read_line_to_string",
    "read_string",
    "retract",
    "retractall",
    "reverse",
    "round",
    "select",
    "setup_call_cleanup",
    "set_prolog_flag",
    "sin",
    "sort",
    "split_string",
    "sqrt",
    "string_codes",
    "string",
    "string_without",
    "style_check",
    "sub_atom",
    "sub_string",
    "subsumes_term",
    "tan",
    "term_hash",
    "term_variables",
    "term_to_atom",
    "throw",
    "transaction",
    "truncate",
    "use_module",
    "var",
    "with_mutex",
    "=..",
    "=:=",
    "=@=",
    "==",
    "=<",
    ">=",
    "\\+",
]

OPERATOR_PRIMITIVES = {"#<", "#>", "#=", "#\\=", "is", "mod", "div", "=..", "=:=", "=@=", "==", "=<", ">=", "\\+"}

REGISTERED_HOST_SURFACES = {
    "append",
    "atom_chars",
    "atom_concat",
    "copy_term",
    "exists_file",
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

PROLOG_CALL_TOKEN = re.compile(r"(?<![A-Za-z0-9_:])'?([A-Za-z_][A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]*)'?\s*\(")
PROLOG_HEAD_TOKEN = re.compile(
    r"^(?:'([^']+)'|([A-Za-z_][A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]*))\((.*?)\)\s*(?::-|\.|-->)",
    re.M,
)

IGNORED_PROLOG_FUNCTORS = {
    ":-",
    "->",
    "arity",
    "body",
    "catcher",
    "clause_info",
    "current_output",
    "cwd",
    "error",
    "except",
    "false",
    "form",
    "fun_meta",
    "fun",
    "ho_specialization",
    "library",
    "library_path",
    "mettafunc",
    "mork",
    "none",
    "partial",
    "path",
    "pipe",
    "parsed",
    "relative_to",
    "runnable",
    "silent",
    "stdout",
    "stderr",
    "stream",
    "syntax_error",
    "true",
    "translated_from",
    "translator_rule",
    "user_input",
    "working_dir",
}

PUBLIC_PROLOG_EXPORTS = {
    "lib_import.pl": {
        "static-import!/3",
        "use-module!/2",
        "git-import!/2",
        "git-import!/3",
        "git-import!/4",
    },
}


def atom_text(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("'") and raw.endswith("'"):
        raw = raw[1:-1]
    return raw.replace("\\\\", "\\")


def split_prolog_list(text: str) -> list[str]:
    out: list[str] = []
    cur: list[str] = []
    quote = False
    escape = False
    depth = 0
    for ch in text:
        if escape:
            cur.append(ch)
            escape = False
            continue
        if ch == "\\":
            cur.append(ch)
            escape = True
            continue
        if ch == "'":
            quote = not quote
            cur.append(ch)
            continue
        if not quote and ch in "([":
            depth += 1
        elif not quote and ch in ")]":
            depth -= 1
        if ch == "," and not quote and depth == 0:
            item = "".join(cur).strip()
            if item:
                out.append(atom_text(item))
            cur = []
        else:
            cur.append(ch)
    item = "".join(cur).strip()
    if item:
        out.append(atom_text(item))
    return out


def strip_prolog_strings_and_comments(text: str) -> str:
    out: list[str] = []
    i = 0
    quote: str | None = None
    while i < len(text):
        ch = text[i]
        if quote is None and ch == "%":
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        if quote is None and text.startswith("0'", i):
            out.append("0'")
            i += 2
            if i < len(text):
                out.append(text[i])
                if text[i] == "\\" and i + 1 < len(text):
                    i += 1
                    out.append(text[i])
                i += 1
            continue
        if ch in {"'", '"'}:
            if quote is None:
                quote = ch
                out.append(ch)
                i += 1
                while i < len(text):
                    cur = text[i]
                    if cur == "\\" and i + 1 < len(text):
                        i += 2
                        continue
                    if cur == quote:
                        out.append(cur)
                        quote = None
                        i += 1
                        break
                    if cur == "\n":
                        out.append("\n")
                    i += 1
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def strip_metta_comments_raw_quotes(text: str) -> str:
    out: list[str] = []
    in_quote = False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == '"':
            in_quote = not in_quote
            out.append(ch)
            i += 1
            continue
        if ch == ";" and not in_quote:
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def tokenize_metta(text: str) -> list[str]:
    text = strip_metta_comments_raw_quotes(text)
    tokens: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch in "()":
            tokens.append(ch)
            i += 1
            continue
        if ch == '"':
            cur = ['"']
            i += 1
            while i < len(text):
                cur_ch = text[i]
                cur.append(cur_ch)
                i += 1
                if cur_ch == '"':
                    break
            tokens.append("".join(cur))
            continue
        cur: list[str] = []
        while i < len(text) and not text[i].isspace() and text[i] not in "();":
            cur.append(text[i])
            i += 1
        if cur:
            tokens.append("".join(cur))
    return tokens


def parse_metta_forms(text: str) -> list[object]:
    tokens = tokenize_metta(text)
    pos = 0

    def parse_one() -> object:
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("unexpected end of token stream")
        tok = tokens[pos]
        pos += 1
        if tok == "(":
            xs: list[object] = []
            while pos < len(tokens) and tokens[pos] != ")":
                xs.append(parse_one())
            if pos >= len(tokens):
                raise ValueError("unclosed MeTTa list")
            pos += 1
            return xs
        if tok == ")":
            raise ValueError("unexpected close paren")
        return tok

    forms: list[object] = []
    while pos < len(tokens):
        try:
            forms.append(parse_one())
        except ValueError:
            break
    return forms


def metta_head(form: object) -> str | None:
    if isinstance(form, list) and form and isinstance(form[0], str):
        return form[0]
    return None


def unwrap_predicate_target(form: object) -> object | None:
    head = metta_head(form)
    if head == "Predicate" and isinstance(form, list) and len(form) >= 2:
        return unwrap_predicate_target(form[1])
    if head == "quote" and isinstance(form, list) and len(form) >= 2:
        return unwrap_predicate_target(form[1])
    return form


def collect_metta_ffi_heads(form: object, out: set[str]) -> None:
    if not isinstance(form, list):
        return
    head = metta_head(form)
    if head in {"translatePredicate", "callPredicate"} and len(form) >= 2:
        target = unwrap_predicate_target(form[1])
        target_head = metta_head(target)
        if target_head and not target_head.startswith("$"):
            out.add(target_head)
    for child in form:
        collect_metta_ffi_heads(child, out)


def metta_ffi_call_heads(path: Path) -> list[str]:
    calls: set[str] = set()
    for form in parse_metta_forms(path.read_text(errors="replace")):
        collect_metta_ffi_heads(form, calls)
    return sorted(calls)


def registered_symbols() -> list[str]:
    text = (PETTA / "src" / "metta.pl").read_text()
    m = re.search(r":-\s*maplist\(register_fun,\s*\[(.*?)\]\)\.", text, re.S)
    if not m:
        raise RuntimeError("register_fun list not found")
    seen: set[str] = set()
    ordered: list[str] = []
    for symbol in split_prolog_list(m.group(1)):
        if symbol in seen:
            continue
        seen.add(symbol)
        ordered.append(symbol)
    return ordered


def special_forms() -> list[str]:
    text = (PETTA / "src" / "translator.pl").read_text()
    forms = set()
    for m in re.finditer(r"HV\s*==\s*('[^']+'|[A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]+)", text):
        forms.add(atom_text(m.group(1)))
    for m in re.finditer(r"^rewrite_streamops\(\[('[^']+'|[A-Za-z0-9_!@#$%^&*+\-/<>=?.|\\]+)", text, re.M):
        forms.add(atom_text(m.group(1)))
    return sorted(forms)


def library_inventory() -> list[tuple[str, int, int, int]]:
    rows = []
    for path in sorted((PETTA / "lib").glob("*")):
        if not path.is_file():
            continue
        text = strip_metta_comments_raw_quotes(path.read_text(errors="replace"))
        type_count = len(re.findall(r"^\(:", text, re.M))
        eq_count = len(re.findall(r"^\(=", text, re.M))
        bang_count = len(re.findall(r"^!\(", text, re.M))
        rows.append((path.name, type_count, eq_count, bang_count))
    return rows


def library_gate(name: str) -> str:
    gates = {
        "lib_builtin_types.metta": "PeTTa-Core when imported",
        "lib_he.metta": "PeTTa-HE-Compat",
        "lib_spaces.metta": "spaces-extra",
        "lib_import.metta": "static-import/git-import/prolog-ffi",
        "lib_import.pl": "static-import/git-import/prolog-ffi",
        "lib_zar.metta": "prolog-ffi",
        "lib_zar.pl": "prolog-ffi",
        "lib_tabling.metta": "prolog-ffi",
        "lib_vector.metta": "vector",
        "lib_combinatorics.metta": "combinatorics",
        "lib_datastructures.metta": "datastructures",
        "lib_roman.metta": "roman",
        "lib_patrick.metta": "patrick",
        "lib_mm2.metta": "mm2",
        "lib_pln.metta": "pln",
        "lib_nars.metta": "nars",
        "lib_llm.metta": "llm/python-ffi",
        "lib_llm.py": "llm/python-ffi",
    }
    return gates.get(name, "library-specific")


def metta_exports(path: Path) -> list[str]:
    text = strip_metta_comments_raw_quotes(path.read_text(errors="replace"))
    exports: set[str] = set()
    for m in re.finditer(r"^\s*\(=\s+\(([^\s()]+)", text, re.M):
        head = m.group(1)
        if not head.startswith("$"):
            exports.add(head)
    for m in re.finditer(r"^\s*\(:\s+([^\s()]+)", text, re.M):
        head = m.group(1)
        if not head.startswith("(") and not head.startswith("$"):
            exports.add(head)
    return sorted(exports)


def prolog_arity(args: str) -> int:
    return len(split_prolog_list(args))


def prolog_defined_predicates(path: Path) -> list[str]:
    text = path.read_text(errors="replace")
    exports: set[str] = set()
    for m in PROLOG_HEAD_TOKEN.finditer(text):
        name = m.group(1) or m.group(2)
        if name in {":-"}:
            continue
        exports.add(f"{name}/{prolog_arity(m.group(3))}")
    return sorted(exports)


def prolog_exports(path: Path) -> list[str]:
    if path.name in PUBLIC_PROLOG_EXPORTS:
        return sorted(PUBLIC_PROLOG_EXPORTS[path.name])
    return prolog_defined_predicates(path)


def python_exports(path: Path) -> list[str]:
    module = ast.parse(path.read_text(errors="replace"))
    return sorted(
        node.name
        for node in module.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_")
    )


def library_exports() -> list[tuple[str, str, list[str]]]:
    rows = []
    for path in sorted((PETTA / "lib").glob("*")):
        if not path.is_file():
            continue
        if path.suffix == ".metta":
            exports = metta_exports(path)
        elif path.suffix == ".pl":
            exports = prolog_exports(path)
        elif path.suffix == ".py":
            exports = python_exports(path)
        else:
            exports = []
        rows.append((path.name, library_gate(path.name), exports))
    return rows


def html_code(text: str) -> str:
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("|", "&#124;")
    )
    return f"<code>{escaped}</code>"


def examples_inventory() -> list[tuple[str, int, int, int]]:
    rows = []
    for path in sorted((PETTA / "examples").glob("*.metta")):
        text = strip_metta_comments_raw_quotes(path.read_text(errors="replace"))
        type_count = len(re.findall(r"^\(:", text, re.M))
        eq_count = len(re.findall(r"^\(=", text, re.M))
        bang_count = len(re.findall(r"^!\(", text, re.M))
        rows.append((path.name, type_count, eq_count, bang_count))
    return rows


def metta_surface_inventory(root: Path) -> list[tuple[str, int, int, int]]:
    rows = []
    if not root.exists():
        return rows
    for path in sorted(root.rglob("*.metta")):
        text = strip_metta_comments_raw_quotes(path.read_text(errors="replace"))
        type_count = len(re.findall(r"^\(:", text, re.M))
        eq_count = len(re.findall(r"^\(=", text, re.M))
        bang_count = len(re.findall(r"^!\(", text, re.M))
        rows.append((str(path.relative_to(PETTA)), type_count, eq_count, bang_count))
    return rows


def host_primitive_inventory() -> list[tuple[str, int, list[str]]]:
    prolog_files = prolog_source_files()
    metta_files = list((PETTA / "lib").glob("*.metta")) + list((PETTA / "python").rglob("*.metta"))
    metta_calls: dict[Path, list[str]] = {path: metta_ffi_call_heads(path) for path in metta_files}
    python_calls = python_host_primitive_calls()
    rows = []
    for primitive in HOST_PRIMITIVES:
        if primitive in OPERATOR_PRIMITIVES:
            pattern = re.compile(r"(?<![A-Za-z0-9_:#\\])" + re.escape(primitive) + r"(?![A-Za-z0-9_])")
        else:
            pattern = re.compile(
                r"(?<![A-Za-z0-9_:#])"
                + re.escape(primitive)
                + r"(?:\s*\(|(?=\s*(?:,|;|-->|\)|\.|$)))"
            )
        locations: list[str] = []
        count = 0
        for path in sorted(prolog_files):
            text = strip_prolog_strings_and_comments(path.read_text(errors="replace"))
            matches = list(pattern.finditer(text))
            if matches:
                count += len(matches)
                locations.append(str(path.relative_to(PETTA)))
        for path in sorted(metta_files):
            matches = [call for call in metta_calls[path] if call == primitive]
            if matches:
                count += len(matches)
                locations.append(str(path.relative_to(PETTA)))
        for path, calls in sorted(python_calls.items()):
            matches = [call for call in calls if call == primitive]
            if matches:
                count += len(matches)
                locations.append(str(path.relative_to(PETTA)))
        if primitive in REGISTERED_HOST_SURFACES and primitive in registered_symbols():
            count += 1
            loc = "src/metta.pl:register_fun"
            if loc not in locations:
                locations.append(loc)
        if count:
            rows.append((primitive, count, locations))
    return rows


def prolog_source_files() -> list[Path]:
    return list((PETTA / "src").glob("*.pl")) + list((PETTA / "lib").glob("*.pl")) + list((PETTA / "python").glob("*.pl"))


def host_primitive_candidates() -> list[str]:
    files = prolog_source_files()
    local_defs: set[str] = set()
    for path in files:
        for indicator in prolog_defined_predicates(path):
            local_defs.add(indicator.split("/", 1)[0])

    candidates: set[str] = set()
    for path in files:
        text = strip_prolog_strings_and_comments(path.read_text(errors="replace"))
        for name in PROLOG_CALL_TOKEN.findall(text):
            if name in local_defs or name in IGNORED_PROLOG_FUNCTORS:
                continue
            if name and name[0].isupper():
                continue
            candidates.add(atom_text(name))
        for primitive in HOST_PRIMITIVES:
            if primitive in OPERATOR_PRIMITIVES:
                continue
            if primitive in local_defs or primitive in IGNORED_PROLOG_FUNCTORS:
                continue
            if re.search(
                r"(?<![A-Za-z0-9_:#])"
                + re.escape(primitive)
                + r"(?=\s*(?:,|;|-->|\)|\.|$))",
                text,
            ):
                candidates.add(primitive)
        for op in OPERATOR_PRIMITIVES:
            if re.search(r"(?<![A-Za-z0-9_:#\\])" + re.escape(op) + r"(?![A-Za-z0-9_])", text):
                candidates.add(op)
    for path in sorted((PETTA / "lib").glob("*.metta")) + sorted((PETTA / "python").rglob("*.metta")):
        for name in metta_ffi_call_heads(path):
            if name in local_defs or name in IGNORED_PROLOG_FUNCTORS:
                continue
            candidates.add(atom_text(name))
    for calls in python_host_primitive_calls().values():
        for name in calls:
            if name in local_defs or name in IGNORED_PROLOG_FUNCTORS:
                continue
            candidates.add(atom_text(name))
    return sorted(candidates)


def python_string_fragments(node: ast.AST) -> list[str]:
    fragments: list[str] = []
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and isinstance(child.value, str):
            fragments.append(child.value)
        elif isinstance(child, ast.JoinedStr):
            fragments.append("".join(part.value for part in child.values if isinstance(part, ast.Constant) and isinstance(part.value, str)))
    return fragments


def python_source_files() -> list[Path]:
    files = [path for path in (PETTA / "python").rglob("*.py") if "tests" not in path.relative_to(PETTA).parts]
    files += list((PETTA / "lib").glob("*.py"))
    return files


def python_host_primitive_calls() -> dict[Path, list[str]]:
    calls: dict[Path, list[str]] = {}
    for path in sorted(python_source_files()):
        try:
            module = ast.parse(path.read_text(errors="replace"))
        except SyntaxError:
            continue
        found: list[str] = []
        for child in ast.walk(module):
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute):
                if isinstance(child.func.value, ast.Name) and child.func.value.id == "janus" and child.func.attr == "consult":
                    found.append("consult")
        for text in python_string_fragments(module):
            for primitive in HOST_PRIMITIVES:
                if primitive in OPERATOR_PRIMITIVES:
                    pattern = re.compile(r"(?<![A-Za-z0-9_:#\\])" + re.escape(primitive) + r"(?![A-Za-z0-9_])")
                else:
                    pattern = re.compile(r"(?<![A-Za-z0-9_:#])" + re.escape(primitive) + r"\s*(?:\(|$)")
                found.extend(primitive for _ in pattern.finditer(text))
        if found:
            calls[path] = found
    return calls


def python_api_inventory() -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    for path in sorted(python_source_files()):
        if path.name == "__init__.py":
            continue
        try:
            module = ast.parse(path.read_text(errors="replace"))
        except SyntaxError:
            continue
        source = str(path.relative_to(PETTA))
        for node in module.body:
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and (not item.name.startswith("_") or item.name == "__init__"):
                        args = [arg.arg for arg in item.args.args]
                        rows.append((f"{node.name}.{item.name}", ", ".join(args), source))
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                args = [arg.arg for arg in node.args.args]
                rows.append((node.name, ", ".join(args), source))
    helper = PETTA / "python" / "helper.pl"
    if helper.exists():
        clauses: dict[str, list[str]] = {}
        text = helper.read_text(errors="replace")
        for match in PROLOG_HEAD_TOKEN.finditer(text):
            name = match.group(1) or match.group(2)
            indicator = f"{name}/{prolog_arity(match.group(3))}"
            if indicator.startswith(("run_metta_helper/", "set_working_dir/", "maybe_enable_silent/")):
                args = ", ".join(split_prolog_list(match.group(3)))
                clauses.setdefault(indicator, [])
                if args not in clauses[indicator]:
                    clauses[indicator].append(args)
        for indicator, args in clauses.items():
            rows.append((indicator, " ; ".join(args), "python/helper.pl"))
    return rows


def hyperon_registered_atoms_inventory() -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    for path in sorted((PETTA / "python").rglob("*.py")):
        try:
            module = ast.parse(path.read_text(errors="replace"))
        except SyntaxError:
            continue
        source = str(path.relative_to(PETTA))
        for node in ast.walk(module):
            if not isinstance(node, ast.Call):
                continue
            if not isinstance(node.func, ast.Name):
                continue
            if node.func.id not in {"G", "OperationObject", "PatternOperation"}:
                continue
            if not node.args:
                continue
            name_node = node.args[0]
            if isinstance(name_node, ast.Constant) and isinstance(name_node.value, str):
                rows.append((name_node.value, node.func.id, source))
    return sorted(set(rows))


def internal_prolog_predicate_inventory() -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for path in sorted(prolog_source_files()):
        source = str(path.relative_to(PETTA))
        for indicator in prolog_defined_predicates(path):
            rows.append((indicator, source))
    return rows


def render() -> dict[Path, str]:
    docs: dict[Path, str] = {}
    docs[OUT_DIR / "registered-symbols.md"] = (
        "# Generated Registered Symbols\n\n"
        "Source: `../PeTTa/src/metta.pl` initial `register_fun` list.\n\n"
        + "\n".join(f"- `{s}`" for s in registered_symbols())
        + "\n"
    )
    docs[OUT_DIR / "special-forms.md"] = (
        "# Generated Translator Special Forms\n\n"
        "Source: `../PeTTa/src/translator.pl` `HV == ...` branches and stream rewrites.\n\n"
        + "\n".join(f"- `{s}`" for s in special_forms())
        + "\n"
    )
    docs[OUT_DIR / "libraries.md"] = (
        "# Generated Library Inventory\n\n"
        "| File | Type declarations | Equations | Runnable forms |\n"
        "| --- | ---: | ---: | ---: |\n"
        + "\n".join(f"| `{name}` | {types} | {eqs} | {bangs} |" for name, types, eqs, bangs in library_inventory())
        + "\n"
    )
    docs[OUT_DIR / "library-exports.md"] = (
        "# Generated Library Export Inventory\n\n"
        "Source: `../PeTTa/lib`. `.metta` exports are heads of top-level `=` and `:` forms; "
        "`.py` exports are top-level public Python functions; `.pl` exports are public predicates "
        "registered or intended for PeTTa import, not every helper predicate defined in the file.\n\n"
        "| File | Gate/Profile | Exported heads |\n"
        "| --- | --- | --- |\n"
        + "\n".join(
            f"| `{name}` | {gate} | {', '.join(html_code(e) for e in exports) if exports else '_none detected_'} |"
            for name, gate, exports in library_exports()
        )
        + "\n"
    )
    docs[OUT_DIR / "examples.md"] = (
        "# Generated Example Inventory\n\n"
        "| File | Type declarations | Equations | Runnable forms |\n"
        "| --- | ---: | ---: | ---: |\n"
        + "\n".join(f"| `{name}` | {types} | {eqs} | {bangs} |" for name, types, eqs, bangs in examples_inventory())
        + "\n"
    )
    docs[OUT_DIR / "python-metta.md"] = (
        "# Generated Python-Side MeTTa Inventory\n\n"
        "Source: `../PeTTa/python/**/*.metta`. These files are auxiliary fixtures and HE-compatibility inputs, "
        "but they are inventoried so the semantic boundary is explicit.\n\n"
        "| File | Type declarations | Equations | Runnable forms |\n"
        "| --- | ---: | ---: | ---: |\n"
        + "\n".join(
            f"| `{name}` | {types} | {eqs} | {bangs} |"
            for name, types, eqs, bangs in metta_surface_inventory(PETTA / "python")
        )
        + "\n"
    )
    docs[OUT_DIR / "python-api.md"] = (
        "# Generated Python Wrapper API Inventory\n\n"
        "Source: public Python classes/functions under `../PeTTa/python/**/*.py`, "
        "`../PeTTa/lib/*.py`, and `../PeTTa/python/helper.pl` wrapper helper predicates.\n\n"
        "| API | Arguments | Source |\n"
        "| --- | --- | --- |\n"
        + "\n".join(f"| `{name}` | `{args}` | `{source}` |" for name, args, source in python_api_inventory())
        + "\n"
    )
    docs[OUT_DIR / "python-he-atoms.md"] = (
        "# Generated Hyperon/Python Atom Inventory\n\n"
        "Source: `../PeTTa/python/**/*.py` calls that construct Hyperon operation atoms. "
        "These atoms are outside the PeTTa CLI but are part of the bundled Python/HE bridge.\n\n"
        "| Atom | Constructor | Source |\n"
        "| --- | --- | --- |\n"
        + "\n".join(
            f"| `{name}` | `{constructor}` | `{source}` |"
            for name, constructor, source in hyperon_registered_atoms_inventory()
        )
        + "\n"
    )
    docs[OUT_DIR / "internal-prolog-predicates.md"] = (
        "# Generated Loaded Prolog Predicate Inventory\n\n"
        "Source: predicates defined by `../PeTTa/src/*.pl`, `../PeTTa/lib/*.pl`, "
        "and `../PeTTa/python/*.pl`. These predicates are not all registered PeTTa "
        "functions, but raw Prolog FFI surfaces can call them after the defining file is loaded.\n\n"
        "| Predicate | Source |\n"
        "| --- | --- |\n"
        + "\n".join(
            f"| `{indicator}` | `{source}` |"
            for indicator, source in internal_prolog_predicate_inventory()
        )
        + "\n"
    )
    docs[OUT_DIR / "repos-metta.md"] = (
        "# Generated Vendored Repo MeTTa Inventory\n\n"
        "Source: `../PeTTa/repos/**/*.metta`. Vendored examples and rule tests are not core PeTTa builtins, "
        "but they are inventoried to prevent accidental omission from audits.\n\n"
        "| File | Type declarations | Equations | Runnable forms |\n"
        "| --- | ---: | ---: | ---: |\n"
        + "\n".join(
            f"| `{name}` | {types} | {eqs} | {bangs} |"
            for name, types, eqs, bangs in metta_surface_inventory(PETTA / "repos")
        )
        + "\n"
    )
    docs[OUT_DIR / "host-primitives.md"] = (
        "# Generated Host Primitive Inventory\n\n"
        "Source: `../PeTTa/src/*.pl`, `../PeTTa/lib/*.pl`, `../PeTTa/python/*.pl`, "
        "Prolog FFI targets embedded in `../PeTTa/lib/*.metta` and "
        "`../PeTTa/python/**/*.metta`, plus Janus Prolog queries and consult calls in "
        "`../PeTTa/python/**/*.py`.\n\n"
        "| Primitive | Occurrences | Source files |\n"
        "| --- | ---: | --- |\n"
        + "\n".join(
            f"| `{primitive}` | {count} | {', '.join(f'`{loc}`' for loc in locations)} |"
            for primitive, count, locations in host_primitive_inventory()
        )
        + "\n"
    )
    return docs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    docs = render()
    failed = False
    for path, content in docs.items():
        if args.check:
            old = path.read_text() if path.exists() else ""
            if old != content:
                failed = True
                print(f"OUTDATED: {path.relative_to(ROOT)}")
                for line in difflib.unified_diff(old.splitlines(), content.splitlines(), fromfile="current", tofile="generated", lineterm=""):
                    print(line)
            continue
        path.write_text(content)
        print(f"wrote {path.relative_to(ROOT)}")
    if failed:
        return 1
    if args.check:
        print("OK: generated inventories are current")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# 14 - Bundled Library and Extension Reference

This chapter lists every file under `../PeTTa/lib` at the pinned commit and
states its conformance status.

The source-derived exported-head inventory is generated at
`spec/generated/library-exports.md`. It is normative for coverage: every
bundled library file must appear there with its gate/profile and detected
exports. The semantics of each `.metta` export are exactly its PeTTa source
definition under the gate in this chapter; `.py` exports are public top-level
Python functions; `.pl` exports are public predicates registered or intended for
PeTTa import, while helper predicates remain covered by the host/source
semantics without being public PeTTa-callable exports.

| File                                | Gate/Profile                                | Normative status                                                                                                                                                                                                                                             |
|-------------------------------------|---------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `lib_builtin_types.metta`           | `PeTTa-Core` when imported                  | Partial type declaration library for selected core operators; it does not declare every native registered symbol. Missing declarations can leave `get-type` results for otherwise-native expressions as structural/list-derived or `%Undefined%` candidates. |
| `lib_he.metta`                      | `PeTTa-HE-Compat`                           | HE compatibility definitions; ordinary PeTTa code, including `if-equal2`.                                                                                                                                                                                    |
| `lib_spaces.metta`                  | `spaces-extra`                              | Extra helpers over `match`, `foldall`, translator predicates.                                                                                                                                                                                                |
| `lib_import.metta`, `lib_import.pl` | `static-import`, `git-import`, `prolog-ffi` | Import helpers, static import, git clone/build integration.                                                                                                                                                                                                  |
| `lib_zar.metta`, `lib_zar.pl`       | `prolog-ffi`                                | Command-line argument helpers and Prolog import wrappers.                                                                                                                                                                                                    |
| `lib_tabling.metta`                 | `prolog-ffi`                                | Prolog tabling/code injection helper.                                                                                                                                                                                                                        |
| `lib_vector.metta`                  | `vector`                                    | Vector math in PeTTa.                                                                                                                                                                                                                                        |
| `lib_combinatorics.metta`           | `combinatorics`                             | Range/choice helpers in PeTTa.                                                                                                                                                                                                                               |
| `lib_datastructures.metta`          | `datastructures`                            | Queue and uniqueness helpers in PeTTa.                                                                                                                                                                                                                       |
| `lib_roman.metta`                   | `roman`                                     | Higher-order/list helper library.                                                                                                                                                                                                                            |
| `lib_patrick.metta`                 | `patrick`                                   | Compose/iterate/translator-rule helpers.                                                                                                                                                                                                                     |
| `lib_mm2.metta`                     | `mm2`                                       | MM2-oriented helper syntax.                                                                                                                                                                                                                                  |
| `lib_pln.metta`                     | `pln`                                       | Probabilistic Logic Networks helper library.                                                                                                                                                                                                                 |
| `lib_nars.metta`                    | `nars`                                      | NARS truth/inference helper library.                                                                                                                                                                                                                         |
| `lib_llm.metta`, `lib_llm.py`       | `llm`, `python-ffi`                         | Python/OpenAI/OpenRouter helper code; network/API-key dependent.                                                                                                                                                                                             |

## 14.1 Library Semantics Rule [N]

For `.metta` libraries, semantics are exactly the PeTTa semantics of loading
that file with `import!` into the requested space. Top-level `!` forms inside a
library execute at import time and may mutate compiler/runtime state.

For exported `.metta` heads, the normative body is the corresponding top-level
`=` or `:` form in `../PeTTa/lib/<file>`. Overloaded heads use PeTTa's normal
equation compilation and typed dispatch. Library symbols not present in
`spec/generated/library-exports.md` are not claimed as public exports.

For `.pl` libraries, semantics are the consulted Prolog predicates they define.
Only predicates listed as public exports in the generated inventory are claimed
as PeTTa-callable library surface; helper predicates are still normative as
steps in the implementation of those public exports.

Raw Prolog FFI can call helper predicates too once a `.pl` file has been
loaded. Those helper predicates are inventoried in
`spec/generated/internal-prolog-predicates.md`; they are not PeTTa library
exports, but their source clauses are still observable through `call`,
`translatePredicate`, `Predicate`/`callPredicate`, and imported host functions.

## 14.2 Source-Defined Export Edge Cases [N]

The source-as-semantics rule includes implementation quirks in bundled
libraries. Notable exported behaviors that are easy to mistake for intended
high-level APIs:

| Export                                                   | Source behavior                                                                                                                                                                                                                                                                                                          |
|----------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `migrateAtoms` from `lib_spaces.metta`                   | Despite its `$ToSpace` parameter, the current source executes `(add-atom $FromSpace $Pattern)` followed by `(remove-atom $FromSpace $Pattern)`. It therefore does not migrate atoms to `$ToSpace`; it matches, re-adds to the source space, then removes from the source space under ordinary PeTTa branch/effect rules. |
| `find` from `lib_spaces.metta`                           | Returns `True` only through a `case` over `(match $space $pattern True)`; match failure selects `Empty False` according to PeTTa `case` semantics, not HE unification semantics.                                                                                                                                         |
| `succeedsPredicate` from `lib_spaces.metta`              | Is installed as a translator rule at import time and constructs a quoted `case` over `translatePredicate`; it exposes Prolog FFI behavior through the generated predicate.                                                                                                                                               |
| `injectPrologCode` and `tabled` from `lib_tabling.metta` | Use `translatePredicate` with `open_string`, `load_files user`, and generated table declarations. They are code-injection surfaces under the `prolog-ffi` gate.                                                                                                                                                          |

## 14.3 Extension Gate Rule [N]

A conformance claim MUST NOT silently include optional libraries. A test that
uses a library outside the base profile must list its gate in expected YAML.

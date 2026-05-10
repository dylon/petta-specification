# Appendix A - Source Map

This appendix maps spec sections to the pinned PeTTa source files.

| Spec section | Source files                                                                                          | Primary predicates/classes                                                                       |
|--------------|-------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `01`         | `src/parser.pl`, `src/filereader.pl`                                                                  | `sread`, `swrite`, `sexpr//3`, `top_forms//2`, `strip/3`, `parse_form/2`                         |
| `02`         | `src/parser.pl`, `src/metta.pl`, `src/translator.pl`                                                  | `swrite_exp//1`, `get-metatype`, `reduce`, `register_fun`                                        |
| `03`         | `src/spaces.pl`                                                                                       | `add_sexp`, `remove_sexp`, `add-atom`, `remove-atom`, `match`, `get-atoms`                       |
| `04`         | `src/translator.pl`, `src/specializer.pl`                                                             | `translate_expr`, `translate_clause`, `reduce`, `build_call_or_partial`, `maybe_specialize_call` |
| `05`         | `src/filereader.pl`, `src/main.pl`, `python/petta.py`, `python/helper.pl`                             | `load_metta_file`, `process_form`, `main`, `PeTTa`, `run_metta_helper`                           |
| `06`         | `src/metta.pl`, `src/translator.pl`                                                                   | initial `register_fun` list and special-form branches                                            |
| `07`         | `src/metta.pl`, `src/translator.pl`                                                                   | `get-type`, `get_function_type`, `typed_functioncall_branch`                                     |
| `08`         | `src/metta.pl`, `lib/lib_import.pl`, `lib/lib_zar.pl`, `python/petta.py`                              | `import!`, `py-call`, `static-import!`, `git-import!`, command-line helpers                      |
| `09`         | all runtime files                                                                                     | exceptions, failure, stdout, process exit, side effects                                          |
| `10`         | this spec plus `../metta-specification/spec/19-bisimilarity.md`                                       | observation comparison                                                                           |
| `11`         | `verification/`, `conformance/`                                                                       | harness scripts and manifests                                                                    |
| `15`         | `src/*.pl`, `lib/*.pl`, SWI-Prolog 10.0.2 host                                                        | unification, choice points, cut, call, dynamic DB, CLPFD, host calls                             |
| `16`         | `src/translator.pl`, `src/spaces.pl`, `src/metta.pl`, `lib/lib_import.pl`                             | effects, transactions, mutexes, concurrency, filesystem/process/random/time                      |
| `17`         | `src/metta.pl`, `python/petta.py`, `python/helper.pl`, `python/HE/pettamorph.py`, `lib/lib_llm.metta` | Janus, Python import/call/conversion/state, Hyperon bridge                                       |

## A.1 Generated Audit Artifacts [N]

The high-level table above is not the coverage boundary. The following
source-derived files are part of the audit surface and MUST be regenerated when
the pinned PeTTa source changes:

| Generated file                                 | Source                                                          | Coverage purpose                                                 |
|------------------------------------------------|-----------------------------------------------------------------|------------------------------------------------------------------|
| `spec/generated/registered-symbols.md`         | `src/metta.pl` initial `register_fun` list                      | Native registered builtin inventory.                             |
| `spec/generated/special-forms.md`              | `src/translator.pl` `HV == ...` branches and stream rewrites    | Translator branch inventory.                                     |
| `spec/generated/semantic-coverage.md`          | `src/metta.pl`, `src/translator.pl`, `spec/12`, `spec/13`       | Verifies every extracted native symbol/form has a normative row. |
| `spec/generated/host-primitives.md`            | `src/*.pl`, `lib/*.pl`, `python/*.pl`, Python/MeTTa FFI strings | SWI primitive classes used by PeTTa.                             |
| `spec/generated/internal-prolog-predicates.md` | `src/*.pl`, `lib/*.pl`, `python/*.pl`                           | Loaded predicates reachable through raw Prolog FFI.              |
| `spec/generated/effect-coverage.md`            | inventories plus `spec/15`-`17`                                 | Maps symbols/forms to host/effect classes.                       |
| `spec/generated/libraries.md`                  | `lib/*`                                                         | Bundled file inventory and top-level form counts.                |
| `spec/generated/library-exports.md`            | `lib/*.metta`, `lib/*.pl`                                       | Exported library heads by gate/profile.                          |
| `spec/generated/examples.md`                   | `examples/*.metta`                                              | Example corpus inventory for future conformance promotion.       |
| `spec/generated/python-metta.md`               | `python/**/*.metta`                                             | Python-side fixture and compatibility MeTTa inventory.           |
| `spec/generated/python-api.md`                 | `python/**/*.py`, `lib/*.py`, `python/helper.pl`                | Python wrapper and bridge API inventory.                         |
| `spec/generated/python-he-atoms.md`            | `python/**/*.py`                                                | Hyperon operation atoms exported by the Python bridge.           |
| `spec/generated/repos-metta.md`                | `repos/**/*.metta`                                              | Vendored repository MeTTa inventory.                             |

`verification/generate_inventory.py --check` and
`verification/semantic_coverage.py --check` are the reference checks for this
appendix.

# Appendix C - PeTTa vs MeTTa HE Difference Ledger

This ledger records known semantic differences that the conformance and
bisimilarity tools classify explicitly. The `Test/status` column names the
PeTTa conformance coverage and, where relevant, the comparator normalization
rule.

| ID | Area | PeTTa behavior | HE behavior / impact | Source section | Test/status | Class |
| --- | --- | --- | --- | --- | --- | --- |
| PHE-001 | Execution model | Source translates to Prolog goals/clauses and runs on SWI-Prolog. | HE uses its Rust interpreter, bindings, and kernel instructions. | `spec/04`, `spec/05` | `conformance/P04-translation/`, `P11-host-core/` | `petta-semantic-difference` |
| PHE-002 | Variables | Source variables are Prolog variables; printed names are host-generated. | HE variables carry names and IDs. | `spec/01`, `spec/09` | `conformance/P02-parser-display/`, alpha comparator | `same` after alpha/display normalization |
| PHE-003 | Failure | Prolog failure drops a branch; `empty` is failure. | HE has explicit `Empty` and `NotReducible` atoms in many positions. | `spec/05`, `spec/09` | `conformance/P05-nondeterminism/`, `P11-host-core/` | `petta-semantic-difference` |
| PHE-004 | Registered symbols | Registered function symbols have `get-metatype = Grounded`. | HE ordinary symbols remain symbols unless grounded atoms. | `spec/07`, `spec/12.11` | `conformance/P10-bisim-diff/001-metatype-plus.metta` | `petta-semantic-difference` |
| PHE-005 | `eval` | Runtime re-translation plus Prolog execution. | HE kernel/interpreter eval over atomspace equations. | `spec/04`, `spec/12.9` | `conformance/P04-translation/002-special-forms.metta` | `petta-semantic-difference` |
| PHE-006 | `chain`/`let` | Both are translated to Prolog unification plus body goals. | HE `chain` is a kernel sequencing instruction with continuation behavior. | `spec/04`, `spec/12.9` | `conformance/P04-translation/001-let-if-case.metta` | `petta-semantic-difference` |
| PHE-007 | `case` default | `(Empty default)` has special translator handling. | HE `case` uses stdlib/kernel behavior around `Empty`. | `spec/04`, `spec/12.9` | `conformance/P04-translation/` | `petta-semantic-difference` |
| PHE-008 | Type system | Type lookup is Prolog predicates and smart dispatch checks. | HE has bidirectional type machinery. | `spec/07` | `conformance/P06-types-dispatch/` | `petta-semantic-difference` |
| PHE-009 | Errors | Many invalid calls fail or throw Prolog exceptions; `catch` maps exceptions to PeTTa `(Error ...)`. | HE uses structured Error/NotReducible behavior. | `spec/09`, `spec/12.9` | `conformance/P11-host-core/` | `petta-semantic-difference` |
| PHE-010 | Imports | `import!` catches errors and fails; `.py` imports mutate Python path. | HE module system has catalogs, module contexts, and structured import errors. | `spec/08`, `spec/12.1` | `conformance/P08-import-ffi/`, `P14-janus-python/` | `feature-gated` |
| PHE-011 | Random | Uses SWI global random predicates; `&rng` overload ignores distinct generator state. | HE has random module semantics and generator objects. | `spec/06`, `spec/12.2` | `conformance/P07-builtins/002-arithmetic-math.metta` | `host-scheduler-dependent` |
| PHE-012 | Side effects | Dynamic database assertions, `nb_setval`, Prolog/Python FFI are first-class effects. | HE effects are through spaces/modules/grounded ops. | `spec/03`, `spec/08`, `spec/12` | `conformance/P12-dynamic-db-effects/`, `P15-host-ffi-effects/` | `feature-gated` |
| PHE-013 | Printing | `swrite` prints lists and variables in PeTTa-specific syntax. | HE Display differs for variables, strings, grounded atoms. | `spec/01`, `spec/09` | `conformance/P02-parser-display/`, alpha comparator | `same` after display normalization or `petta-semantic-difference` |

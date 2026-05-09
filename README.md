# PeTTa Semantic Specification

**Status:** Source-complete for the pinned PeTTa implementation, with generated
coverage gates.
**Normative target:** PeTTa commit `16e92b4ed44be144148de1c810155b9d03e57427`.
**Comparison target:** MeTTa HE / `hyperon-experimental` commit
`3f76dc460da6961f57f69f6c3e550c59c74ada83`.
**Host model:** pinned conformance host SWI-Prolog `10.0.2`, with optional
Janus/Python and extension libraries behind feature gates.

This repository specifies PeTTa as it exists at the pinned commit. It is not a
cleanup proposal. When current PeTTa behavior diverges from MeTTa HE, that
difference is recorded as a PeTTa-vs-HE semantic difference unless a feature
gate or host dependency makes it intentionally outside the base profile.

## Reading Order

1. `spec/00-preamble.md` - status, profiles, notation, source pins.
2. `spec/01-syntax-and-forms.md` - file grammar, parser behavior, display.
3. `spec/02-atoms-and-representation.md` - PeTTa atom domain as Prolog terms.
4. `spec/03-spaces-and-matching.md` - dynamic predicate atomspaces and match.
5. `spec/04-translation-semantics.md` - `translate_expr/3`, dispatch, clauses.
6. `spec/05-evaluation.md` - top-level run semantics and observations.
7. `spec/06-builtins.md` - builtins and special forms.
8. `spec/07-types-and-dispatch.md` - `get-type`, metatypes, typed dispatch.
9. `spec/08-imports-and-ffi.md` - imports, Python, Prolog, feature gates.
10. `spec/09-errors-and-observations.md` - failures, exceptions, output.
11. `spec/10-bisimilarity.md` - PeTTa/HE and PeTTa/alternative comparison.
12. `spec/11-conformance.md` - profiles, manifests, test schema.
13. `spec/12-builtin-reference.md` - per-operation builtin semantics.
14. `spec/13-language-feature-reference.md` - parse/translation/runtime features.
15. `spec/14-library-reference.md` - bundled library inventory and gates.
16. `spec/15-swi-host-semantics.md` - SWI/WAM-style host execution model.
17. `spec/16-effects-isolation-concurrency.md` - effects, transactions, threads.
18. `spec/17-janus-python-semantics.md` - Janus and Python process semantics.
19. Appendices `A-C` - source map, symbol catalogue, HE difference ledger.

## Verification

Run all repository-local checks:

```bash
python3 verification/symbol_coverage.py
python3 verification/semantic_coverage.py
python3 verification/host_coverage.py --check
python3 verification/effect_coverage.py --check
python3 verification/conformance_symbol_coverage.py
python3 verification/library_conformance_coverage.py
python3 verification/forbidden_placeholder_lint.py
python3 verification/xref_check.py
python3 verification/check_profiles.py
python3 verification/generate_inventory.py --check
python3 verification/semantic_coverage.py --check
python3 verification/validate_observation_fixtures.py
make -C mechanization
```

Run the full conformance suite against PeTTa:

```bash
python3 verification/run_petta_conformance.py \
  --petta ../PeTTa/run.sh \
  --conformance-dir conformance \
  --features prolog-ffi,python-ffi,static-import,git-import
```

Run JSON observation producers when the local environment provides their
runtime dependencies:

```bash
python3 verification/run_json_observations.py --conformance-dir conformance --features python-ffi
```

The Python-wrapper JSON fixture requires PeTTa's Python dependencies. Build
the PeTTa-owned Python environment once, then run JSON observations through it:

```bash
python3 verification/setup_petta_python_env.py
"$(cd ../PeTTa && pwd)"/venv/bin/python verification/run_json_observations.py \
  --conformance-dir conformance \
  --features prolog-ffi,python-ffi,static-import,git-import \
  --require-producers
```

Most verification scripts intentionally avoid network access. The PeTTa Python
environment setup installs dependencies declared by `../PeTTa/python`, using
`uv.lock` when available. Feature gates that require network or optional native
libraries are specified but not assumed available.

## Completeness Status

This repository contains a source-indexed semantic specification over PeTTa's
pinned parser, translator, spaces, builtins, imports, and bundled libraries.
The generated inventories and `semantic_coverage.py` make omissions auditable:
every source-extracted native symbol and translator form must have a normative
semantic row.

The host model is part of the normative specification. Rocq files build over
the PeTTa term, alpha-equivalence, observation, host-goal, dynamic database,
transaction, concurrency, Janus, translation, builtin, and bisimilarity
relations that are used as proof-checked semantic interfaces for the prose
rules and conformance tests.

# Completion Audit

This file records the corrections made after the initial scaffold and the
current completeness gate.

## Corrected Areas

- `spec/12-builtin-reference.md` gives per-operation semantics for all symbols
  registered in `src/metta.pl`.
- `spec/13-language-feature-reference.md` specifies parse-time,
  translation-time, and runtime language features individually.
- `spec/14-library-reference.md` inventories every bundled library file and
  links to generated exported heads.
- `spec/15-swi-host-semantics.md`, `spec/16-effects-isolation-concurrency.md`,
  and `spec/17-janus-python-semantics.md` define the SWI/WAM-style host,
  effect, transaction, concurrency, and Janus layers.
- `mechanization/` contains buildable Rocq source for terms, observations,
  SWI variant structure, WAM-style state, dynamic DB, effects, transactions,
  concurrency, Janus conversion, translation classes, builtins, and
  bisimilarity.
- `conformance/P02` through `P15` contain executable tests or feature-gated
  tests.
- Verification scripts cover source inventories, normative semantic rows,
  host primitive coverage, effect coverage, conformance symbol coverage,
  profiles, xrefs, placeholder lint, conformance execution, and Rocq
  compilation.

## Completion Gate

The repository is complete for the pinned PeTTa source when all commands in
`README.md` pass. The gate intentionally fails on stale generated inventories,
missing host primitive coverage, stale effect mapping, unresolved placeholder
language, conformance failures, or unfinished Rocq proofs.

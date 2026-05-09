# Rocq Scope

Rocq proofs provide a checked semantic core for the relations used by the
specification and conformance gates:

- PeTTa runtime term syntax.
- Display-variable normalization for result comparison.
- SWI variant relation preserving variable sharing.
- Space membership after adding atoms.
- Observation equivalence reflexivity and symmetry.
- WAM-style host state with heap, choices, cut barrier, dynamic DB,
  non-backtrackable store, and effect trace.
- Dynamic database insertion and retraction properties.
- Goal execution interfaces for success, failure with state, conjunction,
  disjunction, once, cut, throw/catch, assertion, and effect emission.
- Transaction commit and rollback properties.
- Hyperpose result multiset equivalence.
- Janus conversion relation and conversion length property.
- Translation and builtin classification interfaces.
- Rich observation bisimilarity over base observations and effect traces.

The build gate is:

```bash
make -C mechanization
```

No Rocq file may contain unfinished proof markers; the placeholder lint enforces
that rule.

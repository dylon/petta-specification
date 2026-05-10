# 10 - Bisimilarity

## 10.1 Observational Equivalence [N]

Two PeTTa-like implementations are observationally equivalent on program `P`
iff their observations agree on:

- result atoms modulo PeTTa alpha-equivalence for Prolog variables;
- multiplicity of nondeterministic results;
- order when a test declares order significant;
- stdout/stderr streams after result-protocol normalization;
- exit status and timeout/termination behavior;
- feature-gated side effects when the feature is claimed.

## 10.2 PeTTa vs MeTTa HE [N]

PeTTa and HE are not required to have step-for-step bisimilar internal states.
The comparison relation is between:

- HE observations as defined by `../metta-specification/spec/19-bisimilarity.md`;
- PeTTa observations as defined by `spec/09`.

A PeTTa-vs-HE test must classify every difference as:

| Class                       | Meaning                                                                                                                                                                                                               |
|-----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `same`                      | Observations match modulo the common comparator.                                                                                                                                                                      |
| `petta-semantic-difference` | PeTTa current behavior intentionally differs from HE current behavior.                                                                                                                                                |
| `he-compat-library-gap`     | Difference disappears or changes under `lib_he.metta`.                                                                                                                                                                |
| `feature-gated`             | Difference belongs to an undeclared gate.                                                                                                                                                                             |
| `host-dependent`            | Difference is fully specified by `spec/15` through `spec/17`, but its concrete value depends on host input such as filesystem, argv, clock, random state, process environment, Python state, or optional loaded code. |
| `host-scheduler-dependent`  | Difference is fully specified by `spec/16` but exact interleaving or external input is not deterministic.                                                                                                             |

## 10.3 Alternative MeTTa Using PeTTa Semantics [N]

An alternative implementation claiming PeTTa-semantics conformance must
provide a simulation relation from its configurations to the abstract PeTTa
translation machine:

1. parsing/display relation agrees with `sread`/`swrite`;
2. stored spaces correspond to dynamic predicate facts;
3. function registry and arity facts correspond to `fun/1` and `arity/2`;
4. translation of every special form yields observationally equivalent goals;
5. branch failure, cuts, disjunction, `findall`, and transactions preserve
   PeTTa observations under `spec/15` and `spec/16`;
6. side effects match the event semantics in `spec/16` and `spec/17`.

## 10.4 Formal Model [N]

The formal model has three linked layers:

- an abstract PeTTa term/space/translation relation;
- the SWI/WAM-style host relation in `spec/15`;
- the effect, isolation, concurrency, and Janus relations in `spec/16` and
  `spec/17`.

An alternative implementation simulates all three layers at the observation
boundary. It does not need SWI's internal bytecode layout, but it must preserve
the specified heap/trail/choice/cut, dynamic database, effect, and Python-state
behavior.

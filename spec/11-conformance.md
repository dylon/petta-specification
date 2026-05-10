# 11 - Conformance

## 11.1 Test Layout [N]

Conformance tests live under `conformance/`. PeTTa-specific suites use the
prefix `P`:

| Suite                          | Purpose                                                   |
|--------------------------------|-----------------------------------------------------------|
| `P01-smoke`                    | Basic runnable checks for the harness.                    |
| `P02-parser-display`           | Parser and printer behavior.                              |
| `P03-spaces`                   | Space assertion, removal, matching, order.                |
| `P04-translation`              | Special forms and smart dispatch.                         |
| `P05-nondeterminism`           | `superpose`, `collapse`, cut, branch failure.             |
| `P06-types-dispatch`           | Type facts, metatypes, typed dispatch.                    |
| `P07-builtins`                 | Core registered predicates.                               |
| `P08-import-ffi`               | Feature-gated imports and FFI.                            |
| `P09-he-compat`                | `lib_he.metta` compatibility behavior.                    |
| `P10-bisim-diff`               | PeTTa-vs-HE difference classification.                    |
| `P11-host-core`                | SWI unification, control, answer reification, exceptions. |
| `P12-dynamic-db-effects`       | Dynamic predicate database and non-backtrackable state.   |
| `P13-transactions-concurrency` | Transactions, mutexes, and hyperpose.                     |
| `P14-janus-python`             | Janus/Python FFI under `python-ffi`.                      |
| `P15-host-ffi-effects`         | Expanded Prolog FFI effects under `prolog-ffi`.           |
| `P17-python-api`               | Python wrapper API observations under `python-ffi`.       |

Every suite directory MUST contain either executable `.metta` tests or a
`README.md` explaining why the suite is intentionally metadata-only. Empty
directories are invalid.

## 11.2 Expected YAML-Like Schema [N]

Expected files use a deliberately small YAML-like line format parsed by
`verification/run_petta_conformance.py`, not a general YAML implementation.
Only top-level scalars, booleans, integers, `[]`, and top-level string lists
are supported. Quoting is stripped mechanically from list items that begin and
end with `"`, so quote/backslash-heavy expected values follow this harness
format rather than full YAML escaping rules. Expected files use this schema:

```yaml
results:
  - "42"
stdout_contains: []
stderr_contains: []
stderr_empty: true
exit_code: 0
order_significant: true
alpha_equivalent: true
profile: PeTTa-Kernel
features: []
classification: same
```

`results` are PeTTa `swrite` strings in observed order unless
`order_significant: false`, in which case they are compared as multisets after
alpha normalization.

The CLI YAML harness is line-oriented. PeTTa strings containing raw newline
characters are split by process stdout and require a JSON observation producer
or a wrapper-specific test if the semantic result boundary matters. Because the
CLI harness strips stdout lines and drops empty lines, it also cannot preserve
leading/trailing spaces or empty-atom result lines.

`classification` MUST be one of the classes in `spec/10`. The CLI harness also
validates `stdout_contains`, `stderr_contains`, and `stderr_empty` against raw
process output. CLI expected YAML MUST NOT contain `side_effects`, because the
current CLI cannot distinguish returned result lines from ordinary stdout.
JSON observation tests validate `side_effects` events from `spec/16`; the CLI
result-line protocol is only a projection of those rich observations.
JSON observations MAY also set `alpha_equivalent`; when omitted it defaults to
`true`, matching the CLI harness. If `effect_order_significant` is `false`,
effect events are compared as a multiset by kind, scope, target, and payload;
producer-specific event indexes are ignored for that comparison.

## 11.3 Manifests [N]

Profile manifests live in `conformance/profiles/`. A manifest declares:

```yaml
implementation: PeTTa
profile: PeTTa-Core
source_commit: 16e92b4ed44be144148de1c810155b9d03e57427
features: []
expected_failures: []
```

Expected failures must include a reason and a pointer to `spec/C-he-differences.md`
or a PeTTa issue.

## 11.4 Harness Contract [N]

`verification/run_petta_conformance.py` is the reference harness for PeTTa
CLI-style execution. It runs a PeTTa command against each `.metta` file,
normalizes observed result lines, validates expected YAML schema fields, checks
stdout/stderr substring requirements, and reports pass/fail/skip.
The harness resolves the PeTTa command and conformance directory relative to
the specification repository and runs PeTTa with the specification repository
as cwd, so cwd-relative import fixtures have stable behavior.

Feature-gated tests are skipped when their required features are absent.

The harness walks the conformance tree recursively, so a full run from
`conformance/` includes every `P*` suite.

Because the current PeTTa CLI prints returned results and `println!` output on
the same stdout stream, this harness cannot fully separate result values from
ordinary stdout side effects. Implementations with a JSON observation protocol
SHOULD expose separated `results`, `stdout`, and `stderr` streams and compare
them with `compare_observations.py`.

`verification/run_json_observations.py` is the reference harness for JSON
observation producers. It executes producer fixtures such as Python wrapper API
tests, reads the producer stdout as JSON, and compares it to paired
`.expected.json` files using `compare_observations.py`. Implementation
verification runs SHOULD pass `--require-producers`, which fails any enabled
expected JSON fixture that lacks a paired `.py` or `.sh` producer. Static
expected JSON fixtures without a producer are permitted only as schema-checked
observation examples when that strict flag is not used.
Producer fixtures that exercise PeTTa stdout/stderr effects must capture those
effects internally and include them in the emitted JSON object; producer stdout
itself is reserved for the JSON protocol.

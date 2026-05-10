# 06 - Builtins and Special Forms

## 6.1 Registered Builtin Set [N]

The initial `fun/1` registry is the list passed to `maplist(register_fun, ...)`
in `src/metta.pl`. Appendix `B` is the normative catalogue for the pinned
commit. Any implementation claiming `PeTTa-Core` MUST provide these symbols
with PeTTa-equivalent observations or explicitly record an expected failure.

## 6.2 Arithmetic and Comparisons [N]

Arithmetic operations delegate to SWI-Prolog arithmetic:

| Symbol                                                                                                                 | Predicate                |
|------------------------------------------------------------------------------------------------------------------------|--------------------------|
| `+`, `-`, `*`, `/`, `%`                                                                                                | `is`, `mod`              |
| `min`, `max`, `exp`                                                                                                    | SWI arithmetic functions |
| `pow-math`, `sqrt-math`, `abs-math`, `log-math`, `trunc-math`, `ceil-math`, `floor-math`, `round-math`, trig functions | SWI arithmetic functions |

Comparison operations return atoms `true` or `false`, not `True`/`False`.
Boolean operations are relational over PeTTa booleans `true` and `false`:
non-boolean atoms fail, while variable boolean inputs can bind to `true` and
`false` and expose multiple answers on backtracking.

CLPFD-prefixed operations (`#+`, `#-`, `#*`, `#div`, `#//`, `#mod`, `#min`,
`#max`, `#<`, `#>`, `#=`, `#\=`) use `library(clpfd)` constraints and may bind
Prolog variables.

## 6.3 Random [N]

`random-int` and `random-float` use SWI-Prolog `random_between/3` and
`random/1`. The optional leading argument must unify with atom `&rng`; if it is
a variable, it is bound to `&rng`, and if it is any other value the call fails.
The accepted `&rng` is ignored as a distinct generator object. Seed behavior is
whatever SWI-Prolog random state is in effect; tests requiring deterministic
random output must set the host random state externally or be feature-specific.

## 6.4 Collections [N]

List operations are direct SWI-Prolog operations. Notable details:

- `unique-atom` uses `list_to_set`, preserving first occurrences under SWI
  behavior.
- `alpha-unique-atom` canonicalizes variants with `copy_term`, `numbervars`,
  and `term_hash`; hash collisions are treated as duplicates by current code.
- `sort-atom` uses `msort`.
- `intersection-atom` uses SWI `intersection/3`; duplicates in the first list
  can be preserved when they match the second list, so this is not a
  mathematical set intersection on all inputs.
- `union-atom` is list append and preserves multiplicity.
- `subtraction-atom` computes first-list minus second-list: it removes one
  matching occurrence from the second list for each first-list item when
  possible, and preserves first-list items that are not selected for removal.

## 6.5 I/O, Diagnostics, and Process Exit [N]

`println!` writes `swrite(Arg)` plus newline to stdout and returns `true`.
`readln!` reads a line from stdin, parses it with `sread`, and returns the
parsed term.

`test` and `assert` print diagnostic text and call `halt(1)` on failure.
Process exit is an observable termination/error behavior.

`current-time` and `format-time` read host time and are host/time dependent.

## 6.6 State [N]

`change-state!(Var, Value)` stores `Value` in the current SWI thread's
non-backtrackable global variable `Var` with `nb_setval`. State keys must be
valid SWI global variable names; variables and strings throw host state-key
errors in the pinned host.

`get-state(Var)` reads with `nb_getval`; if the variable is absent, the goal
throws and normally fails unless captured.

`bind!(Var, (new-state Value))` is equivalent to `change-state!`. Other
second-argument shapes have no matching source clause and fail.

## 6.7 Prolog Interop [N]

The `prolog-ffi` gate covers:

- `import_prolog_function`, registering a Prolog predicate as callable from
  PeTTa. With a variable argument, the implementation first tries existing
  `fun/1` facts and can bind the variable to an already registered symbol.
  Non-atom terms are not rejected by the wrapper and can be asserted as raw
  `fun/1` facts, even when they are not useful callable PeTTa heads;
- `Predicate`, converting `[F|Args]` to a Prolog callable term without calling
  it. Its argument is still translated before `Predicate/2` is called, so use
  `quote` when the intended callable has a registered PeTTa head;
- `callPredicate`, `assertzPredicate`, `assertaPredicate`, `retractPredicate`;
- `translatePredicate`.

Except for `Predicate` term construction by itself, these forms can execute
arbitrary Prolog predicates and mutate the host database. Their semantics are
intentionally host-level and are only portable under the `prolog-ffi` gate.

`call` and `reduce` are native PeTTa dispatch forms with different host
exposure. `call` constructs and emits a raw Prolog goal from its supplied list
operand `[Head|Args]`, without checking `fun/1` or `current_predicate/1`.
It can therefore execute visible host predicates such as `atom_length/2` without
prior registration. A non-list `call` operand fails during translation. `reduce`
uses the runtime dispatcher and only invokes registered function symbols or
partial closures; its operand must be a variable or list.

`add-translator-rule!` and `remove-translator-rule!` mutate raw translator hook
facts. Variable hook names are accepted by the source and can install a hook
that matches later translated heads, causing later translation to attempt a
call through that variable hook.

## 6.8 HE Compatibility Library [N for `PeTTa-HE-Compat`]

`lib/lib_he.metta` defines PeTTa-level approximations of selected HE symbols:
`if-equal`, `if-equal2`, `assertEqual`, `assertAlphaEqual`, `unify`, `add-reduct`,
`if-error`, `return-on-error`, `for-each-in-atom`, `evalc`, `unquote`,
`noreduce-eq`, `is-function`, `get-type-space`, `match-types`, and
`match-type-or`.

These are ordinary PeTTa definitions loaded by import. They are not native HE
kernel instructions. Bisimilarity proofs must account for the fact that
compatibility behavior is encoded through PeTTa translation and Prolog
execution.

### 6.8.1 `unify` clause-order interaction with import [N, V5/PT-AUDIT-016]

`lib/lib_he.metta:18-30` defines two clauses for `unify/4` (an `is-a-space` branch and an expression-unification branch). After `(import! &self lib_he)`, these clauses are appended to the dispatch table via `assertz`; standard Prolog clause-order dispatch then tries them in the order they were asserted. A user-defined `(= (unify ...) ...)` after the import is **also** appended via `assertz`, so it tries last.

Programs that override `unify` must either: (a) `remove-atom` the `lib_he`-supplied clauses first, (b) use a different name, or (c) accept that the `lib_he` clauses match first for inputs they accept (e.g., space-shaped first arg). The cut `(cut)` inside the `lib_he` body commits within its goal/clause context per `spec/15.3`, so a successful `lib_he` clause prunes alternatives below it.

This clause-order behavior is normative; programs whose semantics depend on `unify` dispatch must consult the asserted clause-order at run time.

# 03 - Spaces and Matching

## 3.1 Space Representation [N]

A PeTTa space is a Prolog predicate namespace. Adding term `[Rel|Args]` to
space `Space` asserts:

```prolog
Space(Rel, Arg1, ..., ArgN).
```

The current default space is `&self`. A space name is a Prolog atom used as a
predicate functor for dynamic database mutation. Atoms that collide with static
or protected host predicates at the target arity can throw SWI permission
errors when PeTTa tries to `assertz` or `retractall` that predicate. `(is-space
X)` returns `true` only for atoms whose text begins with `&`; it does not check
whether SWI will permit dynamic mutation for that atom and arity.

## 3.2 Adding Atoms [N]

`add-atom(Space, Term, true)` has two cases:

1. If `Term = [=,[F|Args],Body]`, PeTTa stores the equation, registers `F`,
   records arity `len(Args)+1`, translates the clause with `translate_clause`,
   asserts the generated Prolog clause, records `translated_from(Ref, Term)`,
   invalidates specializations of `F`, and returns `true`.
   If translation fails after the storage, registration, arity, or `fun_meta`
   updates, those earlier updates are not rolled back outside a transaction. In
   a nondeterministic context such as `collapse`, the branch may fail while the
   dynamic DB and non-backtrackable compiler metadata still leak. Inside a SWI
   transaction, ordinary fact assertions can roll back on failure, but current
   PeTTa function-equation `add-atom` can still leave a current predicate
   indicator/direct-call failure surface and non-backtrackable `fun_meta`
   metadata after the enclosing transaction fails, as described in `spec/16`.
   The ordinary compiled clause, registry, arity, and space facts roll back
   with the transaction.
2. Otherwise PeTTa only asserts the space predicate fact and returns `true`.
   This non-function path requires `Term` to be a nonempty list `[Rel|Args]`.
   Empty lists and non-list atoms do not assert a fact and fail the `add-atom`
   call rather than returning `true`. An unbound `Term` is not rejected: it can
   unify with the function-equation pattern and make `length/2` enumerate
   possible arities, creating registry/compiler artifacts or later host errors
   as Prolog backtracks through generated shapes.

Top-level function forms use a close variant: they store the equation and
assert the translated clause, but the registration and arity assertion happen
during the parse pass.

## 3.3 Removing Atoms [N]

`remove-atom(Space, Term, Removed)` has two cases:

1. If `Term = [=,[F|Args],Body]`, PeTTa retracts the stored equation, erases
   all compiled clauses recorded as translated from `Term`, updates `fun_meta`,
   invalidates specializations, possibly unregisters `F`, and returns `true`
   iff at least one compiled clause reference was erased. In a fresh process
   where `translated_from/2` has never been created, removing a function
   equation can throw SWI `existence_error(procedure, translated_from/2)`
   before returning a PeTTa `false` branch.
   With duplicate equal function equations, removal erases every compiled
   clause reference for the exact source term but updates only one selected
   `fun_meta` entry and does not retract the parent `arity/2` fact. Stale
   metadata is observable through Prolog FFI and can influence later
   translation or dispatch.
2. Otherwise PeTTa retracts all matching space facts and returns `true`.
   This path also requires a nonempty list term `[Rel|Args]`; empty lists and
   non-list atoms fail. An unbound `Term` can enter the function-removal path
   first and expose `nb_getval`, `translated_from/2`, and
   `current_predicate(F/A)` enumeration or host database errors. Unlike
   `add-atom`, this removal path does not use generative `length/2`.

The non-function case does not report whether a fact was present; it always
succeeds with `true` when the term has the required nonempty-list shape.

## 3.4 Matching [N]

`match(Space, Pattern, OutPattern, Result)` is defined by Prolog unification
against asserted space predicates.

Cases:

- `Pattern == [,]` succeeds once with `Result = OutPattern`. This base case
  does not perform the ordinary `cyclic_term(OutPattern)` guard.
- Pattern `[, Head | Tail]` is conjunctive matching. For each head pattern,
  PeTTa constructs a predicate call in the target space and requires it to
  succeed. It then recurses over the tail. The same Prolog variables thread
  through the whole conjunction.
- If the pattern itself is a variable, `get-atoms(Space, Pattern)` enumerates
  all atoms in the space, then `Result = OutPattern`.
- For list pattern `[Rel|PatArgs]`, PeTTa calls `Space(Rel, PatArgs...)`, then
  `Result = OutPattern`.

`cyclic_term(OutPattern)` is checked before `Result = OutPattern` in the
ordinary variable and list matching clauses. The comma base case above skips
that guard. When `match` is used through the translator, the translated body
goals run after this check, so a body can still create a cyclic output that
escapes matching and may hang later printing. Exceptions from calling the
constructed predicate term are caught and treated as failure, but exceptions
while constructing the term with `=..` are not caught. For example, a non-atom
space name throws a host type error before the call wrapper exists.

## 3.5 Enumeration Order [N]

Space query order is SWI-Prolog clause enumeration order for
`current_predicate/1`, `clause/2`, and predicate calls. For `assertz`, this is
insertion order for matching clauses under ordinary SWI-Prolog behavior.

Tests MAY mark such order as significant when the purpose is to specify PeTTa
current behavior. Cross-implementation bisimilarity SHOULD compare ordinary
nondeterministic results as multisets unless order is explicitly an observed
side effect.

## 3.6 Branch Failure [N]

PeTTa uses Prolog failure to represent no result. `empty(_) :- fail`.
A failed translated goal removes the current branch. `collapse` reifies all
successful branches with `findall`; if none succeed, it returns `()`.

This differs from HE's explicit `Empty` and `NotReducible` handling. PeTTa
programs may still use the symbol `Empty` as data, especially in compatibility
libraries, but ordinary branch failure is Prolog failure.

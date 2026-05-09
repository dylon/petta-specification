# 04 - Translation Semantics

## 4.1 Core Translation Judgment [N]

`translate(t) => (Gs, Out)` means `translate_expr(t, Gs, Out)` succeeds.
Executing the translated expression means calling every goal in `Gs` from left
to right with `call_goals/1` under the host rules in `spec/15`; the final
value is `Out`.

Atomic terms, variables, and `partial(_,_)` translate to themselves with no
goals.

## 4.2 Head Translation and Rewriting [N]

For a list expression `[H0|T0]`, PeTTa first applies `safe_rewrite_streamops`:

| Source pattern | Rewritten term |
| --- | --- |
| `(trace! A B)` | `(progn (println! A) B)` |
| `(unique X)` | `(call (superpose (unique-atom (collapse X))))` |
| `(union (superpose A) (superpose B))` | collapse both sides, `union-atom`, then superpose |
| `(intersection (superpose A) (superpose B))` | collapse both sides, `intersection-atom`, then superpose |
| `(subtraction (superpose A) (superpose B))` | collapse both sides, `subtraction-atom`, then superpose |

The head is then translated recursively. The translated head value `HV`
controls dispatch.

Special-form branches are exact-arity source clauses. If a special-form head is
used with an arity that no branch recognizes, translation falls through to the
ordinary smart-dispatch/data rules after translating the arguments. For
unregistered special-form heads this can return a data expression with
translated subexpressions, such as `(call 3 extra)`; for registered heads such
as `let`, it can return a `partial(...)` closure.

## 4.3 Translator Rules [N]

If `HV` is nonvar and `translator_rule(HV)` holds, PeTTa runs a compile-time
translator hook:

1. If `(: HV TypeChain)` exists in `&self`, argument translation is guided by
   the function type; otherwise arguments are translated normally. Current PeTTa
   does not filter these facts to arrow type chains before destructuring them:
   a non-arrow fact such as `(: HV Foo)` can make the translator-rule path fail.
2. PeTTa appends a fresh goals output variable to the translated argument list.
3. It calls the Prolog predicate named by `HV`.
4. It recursively translates the generated expression.

Translator rules are installed by `(add-translator-rule! HV)` and removed by
`(remove-translator-rule! HV)`.

## 4.4 Special Forms [N]

The following heads are handled before smart dispatch:

| Form | Translation semantics |
| --- | --- |
| `superpose` | A nonempty static list argument becomes Prolog disjunction over branch translations. A static empty list matches the special-form branch but `disj_list([])` has no clause, so top-level processing throws `syntax_error(failed to process form...)`. A dynamic empty list reaches `superpose/2` at runtime and fails normally. |
| `collapse` | Translates body to conjunction and emits `findall(BodyOut, BodyConj, Out)`. Wrong arity does not match the special-form branch and falls through to ordinary dispatch/data handling. |
| `cut` | Emits Prolog cut `!` and returns `true`; scope follows `spec/15.3`. Wrong arity falls through to ordinary dispatch/data handling. |
| `test` | Runs expression through `findall`, collapses singleton result to scalar, compares with expected via `test/3`. |
| `once` | Emits `once(Conj)` for translated body. Wrong arity falls through to ordinary dispatch/data handling. |
| `hyperpose` | Static list uses `concurrent_and` over translated branches; an empty static list fails normally because there is no `member((Goal,Res), [])` worker input. Dynamic list uses runtime `hyperpose_runtime`; worker and ordering rules follow `spec/16.4`. |
| `with_mutex` | Emits SWI `with_mutex(Mutex, Conj)` with isolation rules from `spec/16.3`. The mutex argument is used as raw data and is not translated or evaluated. |
| `transaction` | Emits SWI `transaction(Conj)` with commit and rollback rules from `spec/16.2`. **Note (V5/PT-AUDIT-020)**: SWI `transaction/1` runs as `once` — only the first body answer is kept; nondeterministic body answers are pruned. Cross-link `spec/16.2`. A body relying on backtracking must restructure to avoid `transaction` or use `findall` outside the transaction. |
| `progn` | Evaluates all expressions in order; result is last output. The form requires at least one expression; `(progn)` fails during translation because `last/2` has no output. |
| `prog1` | Evaluates first expression as result, then evaluates rest for effects. The form requires a first expression; `(prog1)` fails during translation. |
| `if` | Evaluates condition as a Prolog conjunction and compares each condition result to atom `true`. Condition nondeterminism is preserved: every `true` condition branch can enter `Then`, and every non-`true` condition branch can enter `Else` in the three-argument form. If condition evaluation fails before producing a value, the whole `if` fails rather than selecting `Else`. The two-argument form fails for non-`true` condition results. Only two- and three-argument forms are special; other arities fall through to ordinary dispatch/data handling. |
| `case` | Nested if-then-else over key unification against case patterns. `(Empty Default)` is used only when key evaluation fails before case-pattern testing; it is not used when the key succeeds and no ordinary pattern matches. A `case` whose branch list contains only `(Empty Default)` fails translation because the remaining normal branch list is empty and `translate_case/5` has no base clause. In the `(Empty Default)` path, current PeTTa emits `(GkConj, CaseGoal) ; \+ GkConj, DefaultThen`; for nondeterministic successful keys with no matching ordinary case, effects in the key expression can run once per key answer in `GkConj` and then again inside `\+ GkConj`. Pattern lists are processed by `constrain_args`: function-headed patterns can be translated and executed while building branch guards, so branch patterns are not purely structural data. All branch-pattern constraint goals are hoisted before the nested case guard; a later branch's failing constraint can veto an earlier matching branch, and constraints can run before key evaluation in the `(Empty Default)` path. Malformed pattern lists can fail translation with `syntax_error(failed to process form...)`. |
| `let`, `chain` | Translates pattern, value, body; emits unification `PatValue = Value` before the pattern goals and value goals, then emits pattern goals before value goals, followed by body goals. Pattern side effects therefore run before value side effects, but both occur after the translated values have already been unified. |
| `let*` | Rewrites binding list to nested `let`. The binding list must be nonempty; `(let* () Body)` fails during translation because no base case exists. |
| `sealed` | Uses `copy_term/4` to isolate selected variables from the translated body. |
| `forall` | Uses Prolog `forall/2` over a generated expression and predicate expression. |
| `foldall` | Uses SWI `foldall/4` over a generated expression, accumulator function, and initial state. |
| `foldl-atom`, `map-atom`, `filter-atom` extended forms | Compile lambda-like variable/body forms to SWI `foldl`, `maplist`, and `include`. |
| `|->` | Generates a counter-named Prolog predicate `lambda_N`, compiles the body, registers it, and returns either the function name or a `partial` closure over free variables. The counter does not check for user predicates or functions already named `lambda_N`; a collision merges clauses under the same Prolog predicate and registry name. |
| `add-atom`, `remove-atom` | Calls the corresponding predicate directly without translating the first two arguments. |
| `match` | Translates space and body; pattern is used structurally as a Prolog pattern. **Note (V5/PT-AUDIT-003)**: although `match/4` in §3.4 is presented with distinct `OutPattern` and `Result` arguments, the translator at `src/translator.pl:257-260` emits `match(S, Pattern, Out, Out)` — the same variable in both positions. The body's translated `Out` is therefore unified with `Pattern` itself; a body that wants a different output must be wrapped in additional unification. This behavior is normative; users reading §3.4 alone should consult this entry. |
| `translatePredicate` | Converts a PeTTa list expression `[Head|Args]` to a direct Prolog goal under `spec/15.8` and `spec/16.6`. A ground non-list argument fails during translation and becomes top-level `syntax_error(failed to process form...)`; an unbound variable operand can first unify with `[Head|Args]` and then throw a SWI instantiation error during `=../2` construction. |
| `call` | Converts the supplied list expression `[Head|Args]` directly to a Prolog goal and emits that goal. It bypasses `fun/1`, `build_call_or_partial`, typed dispatch, and PeTTa exception mediation; missing predicates and host errors propagate according to SWI unless enclosed by PeTTa `catch`. A ground non-list argument fails during translation and becomes top-level `syntax_error(failed to process form...)`; an unbound variable operand can first unify with `[Head|Args]` and then throw a SWI instantiation error during `=../2` construction. |
| `reduce` | Emits runtime `reduce/2` over the expression. Runtime `reduce` is registry-mediated for ordinary PeTTa functions and wraps callable host predicate invocation with exception-to-branch-failure behavior where the source uses `catch(call(Goal), _, fail)`. A variable argument is translated and reduced dynamically; a non-list non-variable argument fails during translation and becomes top-level `syntax_error(failed to process form...)`. |
| `eval` | Emits runtime `eval/2` over the argument without pre-translating it. |
| `quote` | Returns the argument as data. |
| `catch` | Catches Prolog exceptions from the already-translated runtime body according to `spec/15.3` and returns `(Error Type Ctx)` or `(Error Exception)`. It does not catch translation-time failures or compiler side effects that occur while compiling its own argument. |

## 4.5 Smart Dispatch [N]

If no special form applies, PeTTa translates all arguments and then:

1. If the head is a registered atom `fun(HV)`, or a `partial(Fun, Bound)`
   closure, it attempts typed dispatch when `(: Fun TypeChain)` facts exist.
2. A typed dispatch branch translates arguments according to declared input
   types. Arguments whose expected type is `Expression` are passed as data in
   the typed branch. However, the automatic-dispatch path has already called
   ordinary `translate_args(T, ...)` before choosing typed dispatch. Runtime
   goals from that preliminary translation are discarded for typed dispatch,
   but translation-time side effects such as lambda predicate creation have
   already occurred, and preliminary translation failures such as static
   `(superpose ())` can block the typed branch before the raw `Expression`
   argument is accepted. Other typed arguments are translated and checked by
   `get-type` or `get-metatype`.
   Non-arrow type facts are not ignored: `typed_functioncall_branch` requires
   `TypeChain = [->|Xs]`, so any non-arrow `(: F Type)` fact can poison typed
   dispatch for `F` and remove the branch or make the enclosing translation fail.
   For `partial(F, Bound)` heads, current PeTTa checks only the newly supplied
   arguments against the leading declared input types and then appends `Bound`
   afterward. It does not offset expected types by `len(Bound)`, so typed
   dispatch for partial closures can check the wrong type positions.
3. If no type declarations exist, PeTTa calls `build_call_or_partial`.
4. Atomic non-function heads become data lists.
5. List heads are treated as data terms, but function-headed nested sublists
   inside data are translated.
6. Variable or compound heads without a direct callable target use runtime `reduce([HV|Args], Out)`.

## 4.6 Direct Calls and Partial Application [N]

`build_call_or_partial(Fun, Args, Out, Inner, Extra, Goals)`:

- first asks `maybe_specialize_call` for a specialized predicate call;
- otherwise, if a predicate or arity fact exists for `Fun/(len(Args)+1)`,
  and `Fun` is not a current SWI operator with selected arity `=< 2`, emits a
  direct Prolog goal `Fun(Args..., Out)` plus `Extra`;
- otherwise returns `partial(Fun, Args)` and emits only `Extra`.

`reduce([F|Args], Out)` performs the runtime analogue. A registered function
with a callable predicate is invoked; a registered but under-applied function
returns `partial`; a `partial` head appends bound and new args; an unregistered head
returns the original list as data. Runtime direct invocation uses the same
current-operator guard. The `call` special form is separate and bypasses this
guard.

## 4.7 Clause Translation [N]

`translate_clause([=,[F|Args0],Body], Clause)`:

1. optionally constrains head arguments with `constrain_args`;
2. records `fun_meta(Args1, Body)` under non-backtrackable global variable `F`;
3. translates `Body`;
4. if the body result is a partial closure, extends the generated head with
   missing arguments and emits a call to the partial base. This extension path
   requires the partial base predicate to already be visible at the expected
   arity; otherwise clause translation fails after metadata has already been
   recorded;
5. creates a Prolog clause `F(Args..., Out) :- Goals`.

Head argument constraints evaluate function-headed patterns in clause heads and
translate `(cons A B)` into Prolog list structure `[A|B]`.
Malformed function heads, non-atom heads, and host exceptions during head/body
translation fail according to SWI. Top-level processing and `add-atom` may have
already stored the source equation, `arity/2`, `fun/1`, or `fun_meta` metadata
before such a failure becomes visible.

## 4.8 Specialization [N]

`maybe_specialize_call` may generate specialized predicates for higher-order
calls. Specialization is observable through asserted atoms such as
`(: f_Spec_[g] Type)` and through later matching of `&self`.

Specialization:

- copies recorded `fun_meta` entries;
- identifies variables used in function position or higher-order positions;
- creates a deterministic specialization name from the concrete bind set;
- registers the specialization and reuses parent type declarations;
- translates specialized clauses;
- asserts the specialized clauses only if specialization was needed;
- invalidates specializations when the parent function is removed or changed
  through `add-atom`/`remove-atom` space operations.

Failed specialization can write `Not specialized ...` to stdout directly from
`specializer.pl`, even when `silent(true)` is active. The CLI result-line
harness cannot separate that diagnostic stdout from result protocol lines
without an out-of-band observation wrapper.

When a specialization attempt copies parent type declarations to `&self` and
then fails the `specneeded` check, current PeTTa retracts the temporary
specialization registry and arity facts but does not retract those copied type
facts. The orphan type facts are observable by later `match &self`.

Top-level function processing in `filereader.pl` asserts compiled clauses
directly and does not call `invalidate_specializations`. A specialization created
by an earlier runnable in the same process can therefore remain stale when a
later top-level equation for the parent function is loaded.

Invalidating specializations retracts specialization registry and arity facts
but does not retract every `translated_from/2` fact for erased specialized
clauses. Those stale references are part of the observable Prolog dynamic DB
under the Prolog FFI surfaces.

## 4.9 Compilation Side Effects [N]

Translation is not pure. It may register function symbols, assert clauses,
assert arity facts, create lambda predicates, create specializations, assert
type declarations for specializations, and mutate `nb_setval` state used by
the compiler.

These translation-time effects occur while building the Prolog goal list, before
runtime wrappers such as `transaction(Conj)`, `with_mutex(Mutex, Conj)`, or
`catch(Conj, ...)` are invoked. Runtime transaction, mutex, and catch rules
therefore do not roll back or guard side effects already performed by
translation.

These effects are observable through later evaluation, `match &self`, and
dynamic dispatch.

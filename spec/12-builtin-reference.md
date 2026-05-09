# 12 - Exhaustive Builtin Reference

This chapter is the per-operation reference for every symbol registered by
`src/metta.pl` at load time in PeTTa commit
`16e92b4ed44be144148de1c810155b9d03e57427`.

Each row gives the observable PeTTa semantics, not an intended HE-compatible
replacement. `fail` means ordinary Prolog goal failure under `spec/15`, which
removes the current branch unless captured by a surrounding construct.

## 12.1 Identity, Representation, Parsing, and Paths [N]

| Symbol | Arity excluding output | Semantics |
| --- | ---: | --- |
| `id` | 1 | Unifies output with the input term. |
| `repr` | 1 | Output is `swrite(Input)`, a PeTTa display string. |
| `repra` | 1 | Output is SWI `term_to_atom(Input)`. This is host syntax, not PeTTa display. |
| `parse` | 1 | Parses through `sread`, whose first step is SWI `atom_string/2`: strings, atoms, and numbers can be accepted as parse input, variables throw SWI instantiation errors, and failed parses throw `syntax_error`. |
| `sread` | 1 | Same parser predicate as `parse`, registered for direct use; input-domain and error behavior follows the `parse` row. |
| `library` | 1 or 2 | Enumerates paths for each current `library_path/1` fact; two-input form resolves `LibPath/../X/Y`. See `spec/08` for import backtracking through library candidates. |
| `exists_file` | host | Registered SWI predicate; filesystem observation follows `spec/16.5`. |
| `argv` | 1 | Reads the Nth SWI argv item, converting numeric text to a number when possible. |
| `import!` | 2 | Imports a `.metta` file into a space or a `.py` module into Python process state. Missing files and import exceptions are caught and converted to failure. Successful import returns `true`; top-level runnable forms in the imported file execute. |

## 12.2 Arithmetic [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `+` | 2 | `Out is A + B`. |
| `-` | 2 | `Out is A - B`. |
| `*` | 2 | `Out is A * B`. |
| `/` | 2 | `Out is A / B`; host arithmetic exceptions propagate. |
| `%` | 2 | `Out is A mod B`; host arithmetic exceptions propagate. |
| `min` | 2 | `Out is min(A,B)`. |
| `max` | 2 | `Out is max(A,B)`. |
| `exp` | 1 | `Out is exp(Arg)`. |
| `sqrt`, `log`, `cos`, `sin` | registered artifact | Registered in `fun/1` but no PeTTa wrapper predicate is defined at initial load in the pinned commit. Before a host predicate at the selected arity becomes visible, smart dispatch and `reduce` with ordinary PeTTa arity return `partial(Symbol, Args)` or fail. The `call` special form bypasses smart dispatch and can invoke or autoload a visible SWI predicate/evaluable wrapper at the constructed arity, so `(call (sqrt 9))` returns `3.0`; after that host predicate is visible, later smart dispatch or `reduce` for the same symbol/arity can call it directly. |
| `pow-math` | 2 | `Out is A ** B`. |
| `sqrt-math` | 1 | `Out is sqrt(A)`. |
| `abs-math` | 1 | `Out is abs(A)`. |
| `log-math` | 2 | `Out is log(X) / log(Base)`. |
| `trunc-math` | 1 | `Out is truncate(A)`. |
| `ceil-math` | 1 | `Out is ceil(A)`. |
| `floor-math` | 1 | `Out is floor(A)`. |
| `round-math` | 1 | `Out is round(A)`. |
| `sin-math`, `cos-math`, `tan-math` | 1 | Host trigonometric functions. |
| `asin-math`, `acos-math`, `atan-math` | 1 | Host inverse trigonometric functions. |
| `isnan-math` | 1 | Returns `true` iff `A =:= A` fails; otherwise `false`. |
| `isinf-math` | 1 | Source precedence is `A =:= 1.0Inf ; (A =:= -1.0Inf -> Out = true ; Out = false)`. For host-created numeric infinity terms, `+Inf` therefore yields one branch with `Out` unbound and, on backtracking, one `false` branch; `-Inf` yields `true`; finite values yield `false`. PeTTa source tokens such as `1.0Inf` and `-1.0Inf` parse as symbols, not numbers, and direct arithmetic comparison on those symbols throws a host arithmetic error unless mediated by a failure-catching path. |
| `min-atom` | 1 | Output is `min_list(List)`. Fails or throws according to SWI `min_list/2` for empty or non-numeric inputs. |
| `max-atom` | 1 | Output is `max_list(List)`. Fails or throws according to SWI `max_list/2` for empty or non-numeric inputs. |
| `random-int` | 2 or 3 | With `(Min Max)`, output is `random_between(Min, Max)`. With leading argument, that argument must unify with `&rng`; variable generator inputs bind to `&rng`, non-`&rng` inputs fail, and SWI global random state is still used. |
| `random-float` | 2 or 3 | With `(Min Max)`, output is `Min + R * (Max - Min)` for SWI `random(R)`. With leading argument, the same `&rng` unification rule as `random-int` applies. |

## 12.3 CLPFD Arithmetic and Relations [N]

The `#*` family delegates to SWI `library(clpfd)` and may constrain or bind
Prolog variables.

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `#+`, `#-`, `#*` | 2 | `R #= A op B`. |
| `#div`, `#//`, `#mod` | 2 | Integer division/modulo constraints. |
| `#min`, `#max` | 2 | CLPFD min/max constraints. |
| `#<`, `#>`, `#=`, `#\=` | 2 | Return `true` on successful constraint, cut, otherwise `false`. |

## 12.4 Comparisons and Equality [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `<`, `>`, `<=`, `>=` | 2 | Host arithmetic comparison returning `true` or `false`. |
| `==` | 2 | Prolog identity test. Does not bind variables. |
| `!=` | 2 | Negated Prolog identity test. |
| `=` | 2 | Prolog unification. May bind variables. |
| `=?` | 2 | Double-negated unification: tests unifiability without retaining bindings. |
| `=alpha` | 2 | SWI variant equality `=@=`. |
| `=@=` | source predicate only | Defined in `src/metta.pl` but absent from the initial `fun/1` registry. It is not a native PeTTa callable until registered by later host/import action. |

## 12.5 Booleans [N]

PeTTa booleans are lowercase atoms `true` and `false`. Source tokens `True`
and `False` parse to those atoms.

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `and` | 2 | Relational over `bool/1` inputs; variables can bind to `true`/`false`. If first is `true`, result is second; if first is `false`, result is `false`. |
| `or` | 2 | Relational over `bool/1` inputs; variables can bind to `true`/`false`. If first is `true`, result `true`; if first is `false`, result is second. |
| `not` | 1 | Boolean negation over lowercase booleans; variable input enumerates both boolean cases. |
| `xor` | 2 | Relational over `bool/1`; `false` when args are identical, else `true`. |
| `implies` | 2 | Material implication over lowercase booleans; variable inputs can enumerate boolean bindings. |

## 12.6 Nondeterminism [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `superpose` | 1 | Builtin predicate enumerates members of a list. The special form compiles nonempty static alternatives to disjunction; a static empty-list argument is a translation failure, while a dynamic empty list fails normally through `superpose/2`. |
| `empty` | 0 | Always fails. Produces no result branch. |
| `collapse` | special | `findall` over the translated body; returns a list of all successful outputs. |
| `cut` | special | Emits Prolog cut and returns `true`. |
| `once` | special | Runs translated conjunction under `once/1`. |
| `hyperpose` | special | Runs alternatives with SWI `concurrent_and`; result order is host scheduler sensitive. Empty static or dynamic lists fail normally. |

## 12.7 Lists, Tuples, and Multisets [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `cons`, `cons-atom` | 2 | Output `[Head|Tail]`. |
| `decons`, `decons-atom` | 1 | For `[H|T]`, output `[H,T]`; fails on non-list/empty cases. |
| `car-atom` | 1 | Head of nonempty list. |
| `cdr-atom` | 1 | Tail of nonempty list. |
| `first`, `first-from-pair` | 1 | First element of a two-element list. |
| `second-from-pair` | 1 | Second element of a two-element list. |
| `size-atom`, `length` | 1 | List length via SWI `length/2` when used as PeTTa callable. If the list input is a variable, SWI's generative mode can enumerate lists of increasing length; under `collapse` this can diverge or exhaust stack. |
| `index-atom` | 2 | `nth0(Index, List, Elem)`. |
| `unique-atom` | 1 | `list_to_set`. |
| `alpha-unique-atom` | 1 | Requires a list by `must_be(list, A)`. Direct smart calls on non-lists throw a SWI type error; runtime `reduce` catches the exception and turns it into branch failure. For lists, keeps first representative by `copy_term`, `numbervars`, `term_hash`; hash collision behavior is current PeTTa behavior. |
| `sort-atom` | 1 | Uses SWI `msort/2`, preserving duplicates in standard term order. |
| `sort` | host | Registered SWI predicate. One PeTTa input calls `sort/2`; three PeTTa inputs can reach SWI `sort/4`, for example key/order sorting. |
| `msort` | host | Registered SWI predicate. One PeTTa input calls `msort/2`; over-input such as three PeTTa inputs has no visible `msort/4` and falls through as a partial closure. |
| `member` | 1 or 2 | With two PeTTa inputs, wrapper `member(X, L, true)` succeeds when `X` is a member of `L`. With one PeTTa input, smart dispatch appends output and calls SWI `member(Input, Out)`, so it generates lists containing `Input`; under `collapse` this can diverge or exhaust stack. |
| `is-member` | 2 | If `member(X, List)` succeeds, returns `true` once per member proof; duplicate matches produce duplicate `true` answers. If no member proof exists, returns `false` once. |
| `exclude-item` | 2 | Removes items identical to `A` using `exclude(==(A), L, R)`. |
| `union-atom` | 2 | List append. |
| `intersection-atom` | 2 | SWI `intersection/3`; duplicate first-list elements that occur in the second list can produce duplicate output elements, e.g. `(a a b)` intersect `(a c)` yields `(a a)`. |
| `subtraction-atom` | 2 | Computes first-list minus second-list: removes one matching second-list occurrence for each first-list head when possible and keeps first-list heads that are not removed. |
| `unique`, `union`, `intersection`, `subtraction` | stream rewrite | Rewrite `superpose` inputs through collapse, atom operation, and `superpose`. |

## 12.8 Higher-Order and Aggregate Builtins [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `foldl-atom` | 3 or special 5 | Three-arg runtime folds by repeatedly calling `reduce([Func, Acc, H], Acc1)`; special five-arg form compiles an inline variable/body lambda to SWI `foldl`. **Note (V5/PT-AUDIT-021)**: the special-form compilation emits `( number(BG) -> NewAcc is BG ; NewAcc = BG )` per `src/translator.pl:222,228` — when the body's translated output `BG` is a number expression, the lambda evaluates it as arithmetic (`is`), not unification. Bodies producing non-numeric results unify normally. Programs relying on unification with numeric body output need explicit wrapping. |
| `map-atom` | 2 or special 3 | Runtime maps via `reduce([Func,H], R)`; special form compiles variable/body to `maplist`. **Note (V5/PT-AUDIT-021)**: same arithmetic-coercion heuristic as `foldl-atom`. |
| `filter-atom` | 2 or special 3 | Runtime includes items where `reduce([Func,H], true)` succeeds; special form compiles variable/body to `include`. |
| `foldl`, `maplist`, `append`, `reverse`, `last`, `list_to_set` | host | Registered SWI predicates; semantics are SWI's predicate semantics when arity matches. |
| `foldall` | special | Uses SWI `foldall/4` over a generated nondeterministic expression. |
| `forall` | special | Uses Prolog `forall/2`; returns `true` or `false`. |
| `|->` | special | Generates, asserts, and returns a counter-named `lambda_N` PeTTa predicate or partial closure. Names are not checked against existing user predicates; collisions merge clauses. |

## 12.9 Control and Sequencing [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `let`, `chain` | special | Translate pattern, value, and body; emit unification between pattern value and translated value, then body. |
| `let*` | special | Desugars to nested `let`. |
| `if` | special | Condition result must be atom `true` to enter `Then`. Condition backtracking is preserved; non-`true` condition results enter `Else` in the three-argument form, but condition failure does not enter `Else`. Two-arg non-`true` results fail. |
| `case` | special | Key unifies with case patterns in order. `(Empty Default)` is selected only when key evaluation fails before pattern dispatch, not when the key succeeds and no case pattern matches. With `(Empty Default)`, the key expression can be evaluated twice when it succeeds but no ordinary pattern matches because the fallback test uses `\+ GkConj`. Function-headed patterns can execute while constraints are built. |
| `progn` | special | Sequential execution, result is last expression. |
| `prog1` | special | Result is first expression; later expressions execute for effects. |
| `transaction` | special | Runs the translated body under SWI `transaction/1`; SWI dynamic database changes roll back according to host transaction semantics, while non-transactional host side effects are host-dependent. |
| `with_mutex` | special | Runs the translated body under SWI `with_mutex/2` using the first argument as a raw, untranslated mutex identifier. Result is the body result. |
| `sealed` | special | Uses `copy_term/4` to isolate selected variables. |
| `quote` | special | Returns unevaluated argument. |
| `catch` | special | Runs the already-translated expression under SWI `catch/3`. On `error(Type, Ctx)` returns `(Error Type Ctx)`; on other exceptions returns `(Error Exception)`. Translation-time failures while compiling the argument are not caught. |
| `eval`, `reduce`, `call` | special/runtime | Runtime translation/dispatch forms described in `spec/04`. `call` is a raw host-goal construction surface; `reduce` is registry-mediated runtime dispatch and can convert callable exceptions to branch failure. `call` requires a list operand; `reduce` requires a variable or list operand. Over-input falls through to ordinary data/partial behavior under the exact-arity rule in `spec/04.2`. |
| `translatePredicate` | special | Translates its list argument to a Prolog callable and emits that goal directly. It is an arbitrary host predicate execution surface under the Prolog FFI gate. Non-list operands fail during translation. |

## 12.10 Spaces [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `add-atom` | 2 | Adds a fact or function clause to a space; function equations compile and register predicates. Empty/non-list non-function terms fail. Translation failure after equation storage or metadata writes can leak those writes outside transactions; transaction rollback restores dynamic DB writes but not `nb_setval` compiler metadata. Variable terms are generative and can create artifacts/errors by unifying with the function-equation shape. |
| `remove-atom` | 2 | Removes facts or compiled clauses; function removal may unregister symbols and invalidate specializations. Empty/non-list non-function terms fail. Duplicate function removals can leave stale `arity/2` or `fun_meta` metadata. Removing a function equation before `translated_from/2` exists can throw a host `existence_error`; variable terms can enter the generative function-removal path. |
| `match` | 3 | Enumerates space facts with Prolog unification. |
| `get-atoms` | 1 | Enumerates all facts in a space predicate namespace. |
| `is-space` | 1 | Returns `true` for atoms beginning with `&`, else `false`. |

## 12.11 Types and Metatypes [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `get-type` | 1 | Candidate behavior in `spec/07`; returns all candidate answers on backtracking, or `%Undefined%` only if no candidate succeeds. |
| `get-metatype` | 1 | Classification in `spec/02.2`. |
| `get-mettatype` | 1 | Registered spelling from source; no separate predicate is defined at the pinned commit. Smart dispatch returns a partial or fails through `reduce`; the `call` special form constructs `get-mettatype/2` directly and throws `existence_error` unless a host predicate is later provided. |
| `is-var` | 1 | Returns `true` iff Prolog `var/1`. |
| `is-expr` | 1 | Returns `true` iff Prolog `is_list/1`. |

## 12.12 Diagnostics, I/O, Time [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `println!` | 1 | Writes `swrite(Arg)` and newline, returns `true`. |
| `readln!` | 0 | Reads a line and parses it with `sread`; end-of-file is read as the atom `end_of_file` and returned as that symbol. |
| `test` | 2 | Compares actual and expected by `=@=`, prints diagnostic, exits with `halt(1)` on mismatch. |
| `assert` | 1 | Calls a Prolog goal; on failure it prints a diagnostic and exits with `halt(1)`. |
| `trace!` | rewrite | Rewrites to `(progn (println! A) B)`. |
| `current-time` | 0 | Host `get_time/1`. |
| `format-time` | 1 | Takes a format string, calls `get_time`, and formats the current host time with SWI `format_time`. |

## 12.13 State [N]

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `change-state!` | 2 | `nb_setval(Var, Value)`, returns `true`. Variable or string state keys throw host state-key errors; use atom-like keys. |
| `get-state` | 1 | `nb_getval(Var, Value)`, throws/fails if unset or if the key is not a valid SWI global variable name. |
| `bind!` | 2 | Only succeeds for `(new-state Value)`, delegating to `change-state!`. Other second-argument shapes fail. |

## 12.14 Python and Prolog FFI [N under gates]

| Symbol | Gate | Semantics |
| --- | --- | --- |
| `py-call` | `python-ffi` | Calls Python builtins, exactly-one-dot module functions, or object methods via Janus under `spec/17`. Empty spec lists, scalar non-list calls, and `.method` calls with no receiver fail normally; list specs whose first item is non-atom/non-string throw `type_error(atom, Spec)`. Multi-dot specs such as `os.path.join` are treated as builtin names after one-dot module parsing fails. Two-input PeTTa calls reach the source `'py-call'/3` smart-dispatch clause, so the hidden output variable is passed as Janus options and options errors are observable. Three-or-more-input calls have no matching source arity and return partial closures. |
| `import_prolog_function` | `prolog-ffi` | Registers a Prolog predicate name in `fun/1`. With a variable argument, the `fun(N)` guard can bind it to an existing registered symbol instead of asserting a new fact. Non-atom terms are accepted as raw `fun/1` facts by current source. |
| `Predicate` | `prolog-ffi` | Converts `[F|Args]` to callable Prolog term using `=../2`. It does not execute the term or mutate host state by itself, but its PeTTa argument is translated before the call; use `quote` to pass a registered-headed expression as data. Variable or non-callable heads can throw SWI construction errors. |
| `callPredicate` | `prolog-ffi` | Calls a Prolog goal. |
| `assertzPredicate`, `assertaPredicate` | `prolog-ffi` | Mutate Prolog database. |
| `retractPredicate` | `prolog-ffi` | Retracts one matching Prolog clause, returns `true`; returns `false` if no clause. |
| `add-translator-rule!`, `remove-translator-rule!` | `PeTTa-Core` compiler | Mutate PeTTa compile-time translator hook state. The hook target itself may expose Prolog FFI behavior, but adding/removing the hook fact is native compiler-state mutation. Variable hook names are accepted and can match later translated heads, causing translation to attempt a call through the variable hook. |

## 12.15 Host Predicates Registered as Functions [N]

PeTTa registers several SWI or extension predicates directly. They use the
host-call rule in `spec/15.8` at the arity selected by PeTTa smart dispatch.
Smart dispatch appends one PeTTa output argument, so registered host predicates
work naturally only when the selected host arity has a final output position.
Smart dispatch selects any current predicate with `InputArity + 1`, not only
the wrapper arity PeTTa intended for that name. Wrong-arity calls to registered
names can therefore reach unrelated visible host predicates, including SWI/Yall
or system predicates such as `(/)/4`, `not/1`, and `assert/1`, and may throw
their host errors instead of producing a partial.

Semidet predicates such as `exists_file/1` do not become one-argument PeTTa
truth tests: `(exists_file "x")` searches for `exists_file/2` and becomes a
partial/failure artifact, while `(exists_file)` calls `exists_file/1` with an
unbound argument and can throw. Direct semidet host calls require the Prolog FFI
surface, for example `translatePredicate`, under the `prolog-ffi` gate.

If the predicate is not available at runtime, dispatch fails or returns partial
according to `build_call_or_partial`.

| Symbol | Arity | Semantics |
| --- | ---: | --- |
| `atom_concat` | host | SWI `atom_concat/3`; normally called with two PeTTa inputs and one PeTTa output. |
| `atom_chars` | host | SWI `atom_chars/2` at smart-dispatch arity. One PeTTa input calls `atom_chars(Input, Out)`, so atom-to-char-list works; a char-list as the single input is treated as the atom argument and throws `type_error(atom, List)`. Under-instantiated modes throw SWI instantiation errors. Bidirectional char-list-to-atom requires direct Prolog FFI. |
| `copy_term` | host | SWI `copy_term/2` or `copy_term/3` depending on PeTTa input count. One PeTTa input returns a variant copy. Two PeTTa inputs can bind the second input to a copy and return residual goals from `copy_term/3`. |
| `term_hash` | host | SWI `term_hash/2` or bounded hash arities through smart dispatch. Non-ground terms can leave output unbound according to SWI `term_hash/2`; bounded modes such as three PeTTa inputs can call `term_hash/4`. |
| `concat` | host | Host predicate if available at matching arity; otherwise partial/failure behavior follows smart dispatch. |
| `set_hook` | host | Host predicate if provided by imported extensions; otherwise partial/failure behavior follows smart dispatch. |
| `mm2-exec` | host | MORK/MM2 extension predicate when PeTTa is launched with that support; otherwise partial/failure behavior follows smart dispatch. |

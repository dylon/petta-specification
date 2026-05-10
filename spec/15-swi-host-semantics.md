# 15 - SWI-Prolog Host Semantics

## 15.1 Host Runtime [N]

PeTTa execution is PeTTa translation followed by execution of generated
SWI-Prolog goals in a single SWI-Prolog process. The pinned conformance host is
SWI-Prolog `10.0.2`. A conforming alternative implementation may use a
different engine only if it implements the operational rules in this chapter.

The semantic machine is WAM-style:

| Component               | Semantic role                                                                                                             |
|-------------------------|---------------------------------------------------------------------------------------------------------------------------|
| Heap                    | Stores variables, numbers, strings, atoms, lists, and compound terms reachable from PeTTa.                                |
| Environment             | Holds local variables of the current generated goal and compiled predicate call.                                          |
| Trail                   | Records variable bindings that must be undone on backtracking.                                                            |
| Choice stack            | Stores alternatives from disjunction, clauses, nondeterministic builtins, and generated branches.                         |
| Cut barrier             | Marks the choice stack depth visible to a compiled `(cut)`.                                                               |
| Dynamic database        | Stores space facts, generated function clauses, type facts, registry predicates, translator hooks, and specializations.   |
| Non-backtrackable store | Stores thread-local `nb_setval` values such as user states, function metadata, specialization flags, and lambda counters. |
| Effect log              | Records stdout, stderr, halt, filesystem, process, random/time, Prolog FFI, Janus, and concurrency events.                |

The abstract WAM-style state is written:

`<Heap, Env, Trail, Choices, Cut, DB, NB, Effects>`.

Successful goal execution returns zero or more answer states. Failure returns
no answer state. Exceptions return an exception state until caught by `catch`.

## 15.2 Terms, Variables, and Bindings [N]

PeTTa terms are SWI terms:

| Term class          | PeTTa origin                                                                 | Equality behavior                                     |
|---------------------|------------------------------------------------------------------------------|-------------------------------------------------------|
| Variable            | `$name`, `$_`, parser-created variables, Prolog FFI variables                | Identity is variable cell identity.                   |
| Number              | parser numbers, arithmetic results, Python numeric conversion                | Numeric comparison follows SWI arithmetic comparison. |
| String              | quoted source strings and Janus string conversion when configured as strings | String identity is exact text.                        |
| Atom                | symbols, booleans, spaces, function names                                    | Atom identity is interned atom identity.              |
| Proper list         | PeTTa expression/list syntax                                                 | Structural list term.                                 |
| Compound term       | Prolog FFI or Janus object/proxy terms                                       | Host compound term with functor and arguments.        |
| Attributed variable | CLPFD and Janus/foreign surfaces                                             | Variable plus constraint attributes.                  |

Unification `t = u` recursively binds unbound variables, checks existing
bindings, and trails each binding visible to backtracking. PeTTa follows SWI's
default `occurs_check` flag: cyclic terms may be created by unification unless
the surrounding PeTTa code explicitly rejects them with `cyclic_term`.

Identity `t == u` succeeds only when `t` and `u` are the same instantiated term
without binding variables. Unifiability test `=?` is double-negated
unification: it observes whether unification can succeed and discards all
bindings from that test. Variant equality `=@=` and PeTTa `=alpha` compare
terms modulo variable renaming while preserving variable sharing.

## 15.3 Goal Execution [N]

Executing a generated goal transforms the host state:

| Goal form              | Rule                                                                                                                                                    |
|------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|
| `true`                 | Succeeds once with unchanged state.                                                                                                                     |
| `fail` / `false`       | Produces no answer state.                                                                                                                               |
| `G1, G2`               | Runs `G1`; for each answer state, runs `G2`.                                                                                                            |
| `G1 ; G2`              | Pushes alternatives for both goals in source order; answers preserve Prolog choice order unless a concurrent rule applies.                              |
| `Cond -> Then ; Else`  | Runs `Cond`; on first success commits to choices made in `Cond` and runs `Then`; if `Cond` fails, runs `Else`.                                          |
| `Cond *-> Then ; Else` | If `Cond` has at least one answer, runs all `Cond, Then` answers; otherwise runs `Else`.                                                                |
| `\+ G`                 | Succeeds once iff `G` has no answer; bindings made while proving `G` are discarded.                                                                     |
| `call(G)`              | Constructs and invokes a runtime goal; a cut inside `G` is scoped to the meta-called goal.                                                              |
| `once(G)`              | Runs `G` and commits to the first answer.                                                                                                               |
| `!`                    | Discards all choice points younger than the current cut barrier and succeeds once.                                                                      |
| `catch(G, C, R)`       | Runs `G`; if an exception unifies with catcher `C`, discards choice points created by `G`, restores bindings to the catch entry, and runs recovery `R`. |
| `throw(E)`             | Raises exception term `E` and unwinds to the nearest matching `catch`.                                                                                  |

PeTTa `(cut)` compiles directly to `!`. Its scope is the generated Prolog goal
or clause context, not a PeTTa-local marker. This is why PeTTa cut can commit
branches introduced by `superpose`, `case`, type-dispatch disjunctions, and
other translated goals to its left.

## 15.4 Answer Reification [N]

`findall(Template, Goal, List)` runs `Goal` to exhaustion, copies each successful
`Template`, and returns the collected list in answer order. Bindings produced
inside `Goal` do not escape except through copied templates and side effects.
`collapse` is exactly this `findall` rule over the translated body.

`forall(Generator, Test)` succeeds iff for every answer of `Generator`, `Test`
succeeds. Bindings from each iteration are local to that iteration; side
effects from executed goals remain according to their own rules.

`foldall` uses SWI aggregate folding: it enumerates generator answers, applies
the accumulator goal in enumeration order, and returns the final accumulator.

## 15.5 Dynamic Predicate Database [N]

The dynamic database maps predicate indicators to ordered clause lists with
generation metadata and clause references.

| Operation                             | Rule                                                                                                                            |
|---------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|
| `asserta(Clause, Ref)`                | Inserts `Clause` at the front of the predicate's clause list and returns a stable clause reference.                             |
| `assertz(Clause, Ref)`                | Inserts `Clause` at the end of the predicate's clause list and returns a stable clause reference.                               |
| `asserta(Clause)` / `assertz(Clause)` | Same insertion without exposing the reference.                                                                                  |
| `retract(Head)`                       | Selects the first visible matching clause, removes it, and succeeds once; on backtracking it may remove later matching clauses. |
| `retractall(Head)`                    | Removes all visible matching clauses and succeeds once.                                                                         |
| `clause(Head, Body, Ref)`             | Enumerates visible clauses whose heads unify with `Head`, yielding body and reference.                                          |
| `erase(Ref)`                          | Erases the clause identified by `Ref`; erased references cannot be used for successful clause enumeration.                      |
| `current_predicate(Name/Arity)`       | Succeeds for predicate indicators currently known to SWI.                                                                       |

Predicate calls use SWI's logical update view: a call observes the set of
clauses visible when the call starts, plus transaction-local changes visible to
that transaction. New assertions do not affect an already-running call unless
the call is re-entered through a new predicate invocation.

PeTTa spaces are dynamic predicates named by space atoms. Function equations
are both stored as space facts and compiled to dynamic Prolog clauses. Function
removal erases matching compiled clauses and then updates `fun/1`,
`translated_from/2`, specialization metadata, and non-backtrackable function
metadata exactly as the source predicates do. Current PeTTa does not retract
the corresponding `arity/2` facts in this removal path; stale arity facts are
observable through Prolog FFI and can affect later smart dispatch.

## 15.6 Non-Backtrackable Store [N]

`nb_setval(Name, Value)` stores `Value` in SWI's non-backtrackable global
variable table for the current thread. The write is not undone by Prolog
backtracking or transaction rollback. `nb_getval(Name, Value)` reads the
current thread's value or throws when absent. `nb_delete(Name)` removes the
current thread's binding or throws/fails according to SWI behavior when absent.

PeTTa uses this store for user-facing `change-state!`/`get-state`, function
metadata, specialization flags, and lambda counters. Values are not inherited
by `hyperpose` worker threads as PeTTa state, and worker writes do not mutate
the parent thread's value. Transaction rollback does not undo this store;
conformance observations record such writes as non-transactional effects.

## 15.7 Arithmetic, CLPFD, and Host Exceptions [N]

`is/2` evaluates arithmetic expressions and throws host arithmetic exceptions
for uninstantiated operands, domain errors, and evaluation errors. Numeric
comparisons use SWI numeric comparison.

CLPFD predicates from `library(clpfd)` add finite-domain constraints to
variables or test concrete integers. PeTTa's `#<`, `#>`, `#=`, and `#\=`
wrappers cut after a successful constraint and otherwise return `false`.
PeTTa does not invoke labeling, so residual CLPFD constraints can remain in
attributed variables if a caller exposes them through Prolog FFI.

## 15.8 Host Predicate Calls [N]

`callPredicate`, `translatePredicate`, imported Prolog functions, registered
host predicates, and smart dispatch to a current Prolog predicate all use the
same host-call rule except where a wrapper below adds an explicit cut or
exception conversion:

1. Build a callable term from the PeTTa head and arguments.
2. Invoke the term using SWI call semantics.
3. Preserve all variable bindings, failures, exceptions, choice points, and
   side effects exposed by that predicate. Modes that are generative in SWI
   remain generative in PeTTa; under exhaustive contexts such as `collapse`,
   they can diverge or exhaust host stack.
4. Smart dispatch to registered `fun/1` names emits a direct Prolog call when
   either `current_predicate(Name/Arity)` succeeds or a PeTTa `arity(Name,
   Arity)` fact exists for the arity implied by the PeTTa input count plus
   output. It can therefore call unrelated visible host predicates for the
   same name at other arities, such as `(/)/4`, `not/1`, or `assert/1`, and
   propagate their host exceptions. Stale `arity/2` metadata can also force a
   direct call even when no predicate currently exists, yielding a host
   `existence_error` instead of a partial fallback.
5. `retractPredicate` calls `retract(G), !` and returns `true` after the first
   matching retraction only; if no clause matches, it returns `false`.
6. If the call is made through PeTTa `reduce`, exceptions are caught and
   converted to branch failure where the source uses `catch(call(Goal), _, fail)`.

This rule covers the SWI predicates PeTTa invokes directly, including
`atom_concat`, `atom_chars`, `copy_term`, `term_hash`, `atom_string`,
`atom_number`, `atom_codes`, `string_codes`, `atomic_list_concat`, `=../2`,
`compound_name_arguments`, `format`, `format_time`, `get_time`,
`current_prolog_flag`, `read_file_to_string`, `read_line_to_string`,
`read_string`, `open`, `open_string`, `close`, `exists_file`,
`exists_directory`, `make_directory_path`, `absolute_file_name`, `directory_file_path`,
`file_name_extension`, `file_directory_name`, `file_base_name`, `consult`,
`ensure_loaded`, `prolog_load_context`, `use_module`, `load_files`, `qcompile`,
`process_create`, `set_prolog_flag`, `atomics_to_string`, list predicates, type tests such as
`nonvar`, arithmetic and comparison operators such as `=:=`, `=<`, `>=`, `==`,
`=@=`, `\+`, and CLPFD operators such as `#=`, `#<`, `#>`, `#\=`, arithmetic
helpers such as `sqrt`, `acos`, `asin`, `atan`, `cos`,
`ceil`, `floor`, `sort`, and `truncate`, module-loading predicates, predicates
imported through `.pl` libraries, and Prolog FFI targets embedded in `.metta`
libraries such as `lib_tabling.metta`.

Raw FFI can also call PeTTa's loaded implementation predicates directly, not
only public registered symbols. The generated inventory
`spec/generated/internal-prolog-predicates.md` lists the predicates defined by
the loaded `src/*.pl`, `lib/*.pl`, and `python/*.pl` files. Their semantics are
their source clauses under this host-call rule whenever a Prolog FFI surface
constructs and calls them.

The generated host-primitive coverage gate tracks the pinned source uses of:
`#<`, `#>`, `#=`, `#\=`, `absolute_file_name`, `abolish`, `abs`, `acos`, `append`, `asserta`,
`assertz`, `asin`, `atan`, `atom`, `atom_chars`, `atom_codes`, `atom_concat`,
`atom_number`, `atom_string`, `atomic`, `atomic_list_concat`, `autoload`,
`=..`, `bagof`, `blanks`, `blanks_to_nl`, `call`, `catch`, `ceil`, `char_code`, `clause`, `close`,
`compound`, `compound_name_arguments`, `concurrent_and`, `consult`, `copy_term`,
`cos`, `current_op`, `current_predicate`, `current_prolog_flag`, `cyclic_term`,
`directory_file_path`, `div`, `empty_assoc`, `ensure_loaded`, `eos`, `erase`,
`exclude`, `exists_directory`, `exists_file`, `file_base_name`,
`file_directory_name`, `file_name_extension`, `findall`, `flatten`, `floor`,
`foldall`, `foldl`, `forall`, `format`, `format_time`, `functor`, `get_assoc`,
`get_time`, `halt`, `include`, `initialization`, `intersection`, `is`,
`is_list`, `last`, `length`, `list_to_set`, `listing`, `load_files`, `log`,
`make_directory_path`, `maplist`, `max_list`, `member`, `memberchk`, `min_list`,
`mod`, `msort`, `must_be`, `nb_delete`, `nb_getval`, `nb_setval`, `nonvar`,
`nth0`, `number`, `number_codes`, `numbervars`, `once`, `open`, `open_string`, `phrase`,
`portray_clause`, `process_create`, `prolog_load_context`, `put_assoc`,
`py_call`, `qcompile`, `random`, `random_between`, `read_file_to_string`,
`read_line_to_string`, `read_string`, `retract`, `retractall`, `reverse`,
`round`, `select`, `setup_call_cleanup`, `set_prolog_flag`, `sin`, `sort`, `split_string`, `sqrt`,
`string`, `string_codes`, `string_without`, `style_check`, `sub_atom`,
`sub_string`, `subsumes_term`, `tan`, `term_hash`, `term_variables`,
`term_to_atom`, `throw`, `transaction`, `truncate`, `use_module`, `var`,
`with_mutex`, `=:=`, `=@=`, `==`, `=<`, `>=`, `\+`, and `.metta`-embedded FFI calls such as `atomics_to_string`.

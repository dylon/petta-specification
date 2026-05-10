# 16 - Effects, Isolation, and Concurrency

## 16.1 Effect Events [N]

An observable PeTTa run is a result stream plus an effect trace. Each effect is
recorded as:

`event(Index, Kind, Scope, Target, Payload)`.

| Kind         | Scope             | Payload rule                                                                                     |
|--------------|-------------------|--------------------------------------------------------------------------------------------------|
| `stdout`     | process           | Text written by `format`, `println!`, Python stdout, or foreign output routed to current output. |
| `stderr`     | process           | Text written to current error or Python stderr.                                                  |
| `stdin`      | process           | Text read from standard input by `readln!` or host predicates exposed through FFI.               |
| `halt`       | process           | Exit code requested by `halt/1`.                                                                 |
| `dynamic-db` | transaction-aware | Assertion, retraction, erasure, or predicate-property change.                                    |
| `nb-store`   | thread-local      | `nb_setval`, `nb_getval`, or `nb_delete` observation in the current SWI thread.                  |
| `filesystem` | process           | File existence, open, read, write, qcompile, consult, or path mutation.                          |
| `process`    | process           | `process_create`, shell, git, argv, or environment interaction.                                  |
| `random`     | process           | Draw from SWI global random state.                                                               |
| `time`       | process           | Read from host clock or timezone formatting.                                                     |
| `prolog-ffi` | process           | Arbitrary direct Prolog goal call or code injection.                                             |
| `janus`      | process           | Python call, module import, object conversion, or Python exception.                              |
| `thread`     | scheduler         | Worker creation, mutex acquisition, answer copy, cancellation, or interleaving.                  |

The CLI harness can observe only a stdout/stderr/exit/result projection of this
trace. Full-trace conformance for an alternative implementation uses the JSON
observation schema in `spec/09`; effectful tests that provide JSON observations
must compare `side_effects` by index, event kind, scope, target, and payload.
If `effect_order_significant` is false, scheduler-controlled interleavings are
compared as a multiset by event kind, scope, target, and payload; producer
indexes are ignored because they are normally assigned in emission order.

## 16.2 Transaction Semantics [N]

PeTTa `(transaction Expr)` translates its body first and then emits
`transaction(Conj)`, where `Conj` is the translated body and output binding.
Translation-time effects described in `spec/04.9` happen before this runtime
transaction begins.

| Case                            | Result                                                                                                                |
|---------------------------------|-----------------------------------------------------------------------------------------------------------------------|
| Body succeeds                   | The first body answer is used because SWI transaction runs as `once`; dynamic DB mutations become atomically visible. |
| Body fails                      | Transaction fails and all transaction-local dynamic DB mutations are discarded.                                       |
| Body throws                     | Transaction discards transaction-local dynamic DB mutations and rethrows the exception.                               |
| Nested transaction succeeds     | Inner commits into the enclosing transaction state; outer commit controls external visibility.                        |
| Nested transaction fails/throws | Inner local dynamic DB mutations are discarded before control returns to the outer transaction.                       |
| Generation limit exceeded       | `representation_error(transaction_generations)` is thrown.                                                            |

Transactions isolate dynamic predicates from other threads: the transaction
sees the dynamic DB snapshot at transaction entry plus its own writes; other
threads see none of those writes until commit.

This isolation is scoped to the thread running the SWI `transaction/1` goal.
`hyperpose` branches are executed by `concurrent_and` worker threads, so a
worker dynamic-DB mutation is not automatically parent-transaction-local. A
worker does not see uncommitted parent-thread transaction writes, but a worker
write made outside its own transaction can become process-visible even if the
parent transaction later fails or throws. A branch that needs rollback must
open its own transaction inside the worker.

The following effects are not dynamic DB effects and therefore are not rolled
back by PeTTa transactions: stdout/stderr writes, `halt`, `nb_setval`,
filesystem writes, process creation, random draws, time reads, Janus calls,
Python state mutation, and arbitrary foreign side effects. They remain in the
effect trace even when the transaction fails or throws.

For `add-atom` of function equations inside a transaction, current PeTTa is not
equivalent to an atomic source-level function definition update. Ordinary space
facts can roll back, but a failed enclosing transaction can still leave a
current predicate indicator/direct-call failure surface and non-backtrackable
`fun_meta` compiler metadata visible afterward. The compiled clause and
ordinary registry, arity, and space facts are dynamic DB writes and roll back.
A conforming implementation of current PeTTa semantics must preserve this
observable leak; a stricter transactional function definition update is a
semantic difference.

## 16.3 Mutex Semantics [N]

PeTTa `(with_mutex Mutex Expr)` translates to `with_mutex(Mutex, Conj)`.
`Mutex` is not translated or evaluated first; any expression-looking term in
that position is passed to SWI as the mutex identifier data.

| Case                               | Result                                                                                                                                                                              |
|------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Mutex absent                       | SWI creates or resolves a mutex alias for the atom-like identifier.                                                                                                                 |
| Body succeeds with choices         | Choices are destroyed as in `once`; the first answer is returned.                                                                                                                   |
| Body fails                         | Mutex is unlocked and the whole form fails.                                                                                                                                         |
| Body throws                        | Mutex is unlocked and the exception is rethrown.                                                                                                                                    |
| Recursive or competing acquisition | Follows SWI mutex ownership and blocking behavior.                                                                                                                                  |
| Non-mutex identifier               | Because PeTTa passes the raw term to SWI, strings, lists, numbers, and other non-mutex terms throw SWI `type_error(mutex, Term)`; an unbound variable throws `instantiation_error`. |

All effect events inside the critical section occur while the mutex is held.
The mutex serializes critical sections using the same mutex identifier; it does
not make non-transactional effects reversible.

## 16.4 Hyperpose and `concurrent_and` [N]

PeTTa `(hyperpose (E1 ... En))` compiles each branch to a goal/result pair and
runs:

`concurrent_and(member((Goal, Res), Branches), (call(Goal), Out = Res))`.

Dynamic-list hyperpose runs `concurrent_and(member(Expr, Exprs), eval(Expr, Out))`.
If the branch list is empty, `member/2` has no worker input and the form fails
without producing a result.

| Aspect                                 | Semantics                                                                                                                                                         |
|----------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Worker input                           | Generator terms are copied from the caller into worker threads.                                                                                                   |
| Worker output                          | Successful answer terms are copied back into the caller.                                                                                                          |
| Result ordering                        | The answer multiset is logical; order is scheduler-controlled.                                                                                                    |
| Failure                                | Failed worker tests produce no answer.                                                                                                                            |
| Exception                              | A worker exception terminates the concurrent form with that exception.                                                                                            |
| Early commit                           | If the caller commits or throws while workers are active, SWI reclaims worker resources.                                                                          |
| Dynamic DB                             | Workers share committed dynamic predicates; transaction-local visibility follows transaction rules.                                                               |
| Worker DB writes in parent transaction | A parent-thread transaction does not make worker writes local to that parent transaction; worker writes can leak if the parent later rolls back.                  |
| Non-backtrackable state                | Workers use their own thread-local `nb_setval` state. Parent writes are not PeTTa-visible in workers, and worker writes do not mutate the parent thread's values. |
| Output                                 | stdout/stderr interleavings are scheduler-controlled.                                                                                                             |

Conformance tests for hyperpose compare multisets or explicit
scheduler-classified traces, never a single fixed interleaving unless the test
uses one branch.

## 16.5 Filesystem, Process, Time, and Random [N]

Path resolution uses `working_dir/1`, SWI absolute path predicates, and PeTTa's
`library_path/1` stack. `exists_file`, `open`, `consult`, `qcompile`,
`load_files`, and generated `.pl`/`.qlf` writes are filesystem effects.

`git-import!` creates directories, runs `git clone`, optionally runs `sh`, and
adds the repository to `library_path/1`. These are process, filesystem, and
network effects under the `git-import` gate.

`random-int` calls SWI `random_between/3` and `random-float` calls SWI
`random/1`; both use the current SWI thread's random state. Hyperpose worker
draws therefore do not advance the parent thread's sequence. State advancement
follows the SWI predicate being called, including the degenerate
`random_between(Min, Min, Min)` case that need not draw. The accepted `&rng`
argument is syntactic only in current PeTTa and does not select a separate
generator.

`current-time` calls `get_time/1`. `format-time` takes a format string, calls
`get_time/1` and `format_time/3`, and formats the current host time.

## 16.6 Prolog FFI and Code Injection [N]

`Predicate`, `call`, `callPredicate`, `translatePredicate`, `assertaPredicate`,
`assertzPredicate`, `retractPredicate`, `import_prolog_function`,
`static-import!`, `use-module!`, `consult_file`, `use_module_file`,
`injectPrologCode`, and library import helpers expose direct SWI semantics.

`Predicate` alone constructs a callable term. It becomes an execution or
database effect only when that term is passed to a calling/asserting/retracting
surface. PeTTa `call` constructs a Prolog goal directly from the supplied PeTTa
expression and executes it as part of the generated goal list.

The observable contract is:

1. A constructed Prolog goal is called exactly as SWI would call it.
2. Backtracking can expose multiple answers when the PeTTa calling context
   leaves choice points open.
3. Exceptions propagate unless a PeTTa or Prolog `catch` catches them.
4. `retractPredicate` is not a plain nondeterministic host call: it cuts after
   the first successful `retract/1` and returns `false` only when no match
   exists.
5. Database mutations, module imports, table declarations, qcompile, and
   loaded code become process-global effects unless contained by transaction
   rules that apply to the specific dynamic DB mutation.
6. Code injection surfaces are portable only under explicit `prolog-ffi`
   gates, but their behavior is still fully specified by this host model.

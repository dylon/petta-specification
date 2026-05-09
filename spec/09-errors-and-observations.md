# 09 - Errors and Observations

## 9.1 Observable Run Result [N]

A PeTTa run observation is:

```text
Obs = {
  results: list of printed result atoms,
  stdout: ordered stdout bytes not consumed as result protocol,
  stderr: ordered stderr bytes,
  exit_code: integer,
  timed_out: bool,
  exceptions: list of captured or process-level exceptions when available,
  side_effects: structured effect events as defined in `spec/16`
}
```

The plain CLI only exposes stdout, stderr, exit code, and timeout. The Python
API exposes result strings directly. A conformance shim may use either route
but must declare which observation boundary it uses.

## 9.2 Failure [N]

Ordinary Prolog failure removes a branch. It is not printed and is not an
`Error` atom. `empty` is defined as a predicate that always fails.

`collapse` converts zero successful branches to `()` because `findall`
returns the empty list and `swrite([])` is `()`.

## 9.3 Exceptions [N]

Parser and form-processing errors throw Prolog exceptions such as
`error(syntax_error(Msg), none)`. Uncaught exceptions normally terminate the
run with a nonzero process status and host-formatted error text.

Parser diagnostic line numbers are counted over the stripped input supplied to
`top_forms//2`, not necessarily original source line numbers. Because comment
stripping removes comment text and the following newline, line numbers after
comments can differ from physical source line numbers.

PeTTa expression `(catch Expr)` catches exceptions thrown while running the
translated body and returns either:

- `(Error Type Ctx)` for exceptions of shape `error(Type, Ctx)`;
- `(Error Exception)` for other exception terms.

## 9.4 Process Exit [N]

`test` and `assert` call `halt(1)` on failure. This exits the process; it is
not catchable as a PeTTa `Error` atom under ordinary CLI execution.

## 9.5 Side Effects [N]

Observable side effects are `spec/16` events and include:

- stdout from `println!`, `test`, imports, git clone/build messages, and CLI
  result printing;
- dynamic predicate assertions/retractions for spaces, functions, types, and
  compiler metadata;
- thread-local non-backtrackable global variable writes through `nb_setval`;
- Python module imports and calls;
- Prolog database mutation through FFI predicates;
- filesystem, process, network, MORK, FAISS, and LLM effects under gates.

Side effects caused by failed branches are retained unless `spec/16.2` marks
the particular dynamic database mutation as transaction-local and the enclosing
transaction fails or throws.

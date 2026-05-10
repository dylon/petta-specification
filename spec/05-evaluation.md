# 05 - Evaluation and Runner Semantics

## 5.1 Loading Files [N]

`load_metta_file(File, Results, Space)` reads the file, strips comments, parses
top-level forms, parses each form with `sread/2`, processes each parsed form,
and appends all runnable result lists into `Results`.

The CLI `src/main.pl` sets `working_dir(Dir)` from the input file path before
calling `load_metta_file(File, Results)`.

`main/0` has three argv modes:

| SWI argv   | Behavior                                                                                                                                                                               |
|------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `[]`       | Runs `prolog_interop_example`, prints a compiled sample, and halts.                                                                                                                    |
| `[mork]`   | Runs `prolog_interop_example`, then `mork_test`.                                                                                                                                       |
| `[File|_]` | Treats the first argument as the PeTTa file. Remaining arguments are ignored by `main/0`, though `silent`, `--silent`, and `-s` have already been read by `filereader.pl` during load. |

Passing only `silent`, `--silent`, or `-s` therefore attempts to load a file with
that name.

There is no native REPL entrypoint in `src/main.pl`. Running PeTTa with no file
does not start an input loop; it runs `prolog_interop_example`. REPL-like
programs, such as `examples/repl.metta`, are ordinary PeTTa files built from
`readln!`, `eval`, `println!`, and recursion. Their EOF, parse-error, branch
failure, and side-effect behavior is exactly the behavior of those user-level
forms.

## 5.2 Processing Forms [N]

`process_form/3` cases:

| Parsed form  | Behavior                                                                                                                      |
|--------------|-------------------------------------------------------------------------------------------------------------------------------|
| `expression` | Calls `add-atom(Space, Term, true)` and produces no result.                                                                   |
| `function`   | Stores the equation, translates it to a Prolog clause, asserts the clause, records `translated_from`, and produces no result. |
| `runnable`   | Translates `(collapse Term)`, calls all generated goals, and returns the resulting list.                                      |

The top-level runnable wrapper means every `!Term` observes all successful
solutions of `Term` as one list. A branch failure contributes no item.

## 5.3 CLI Output [N]

In silent mode, the CLI maps `swrite` over `Results` and prints each top-level
result item on its own line with `format("~w~n")`.

Because `Results` is the concatenation of runnable result lists, PeTTa CLI
output does not preserve a blank-line directive boundary by default. The
conformance shim in this repository runs PeTTa with `silent`, strips each
stdout line, drops blank lines, and treats the remaining lines as observed
result items unless a test format requires wrapper instrumentation. This CLI
projection therefore loses leading/trailing spaces, empty-atom result lines,
and blank fragments from raw-newline strings.

Result strings are printed with `format("~w~n")`. If `swrite` returns a string
containing raw newline characters, the CLI projection splits that one semantic
result across multiple process stdout lines. This is a CLI observation artifact,
not a distinct PeTTa result item in the richer observation model.

Without silent mode, `process_form/3` also prints colored compiler diagnostics,
source forms, and generated Prolog goals to stdout. Those diagnostic lines are
stdout effects, not result protocol lines.

## 5.4 Python API [N]

`PeTTa.process_metta_string` and `PeTTa.load_metta_file` call
`run_metta_helper/4` through Janus. Results are returned as Python lists of
canonical `swrite` strings.

`run_metta_helper`:

- may assert `silent(true)` when verbose mode is false;
- sets `working_dir` for `load_metta_file`;
- calls the target Prolog predicate;
- maps `swrite` over results.

The Python wrapper consults `src/main.pl` and `python/helper.pl` only once per
Python process, so dynamic predicates and global state persist across PeTTa
instances in the same process.

## 5.5 Evaluation of `eval` [N]

The PeTTa builtin `eval(C, Out)` translates `C` at runtime and calls all
generated goals. It is a recursive invocation of PeTTa translation, not HE
kernel `eval`.

Consequences:

- `eval` can trigger compilation side effects;
- `eval` follows PeTTa smart dispatch and special forms;
- `eval` may fail as a Prolog goal rather than return `NotReducible`;
- `eval` can be captured by PeTTa `catch`.

## 5.6 Determinism and Multiplicity [N]

Nondeterminism is Prolog nondeterminism. Multiplicity is preserved by
`findall` and disjunctions unless a builtin such as `unique-atom` removes
duplicates.

Clause order, disjunction order, and list order are observable when results are
printed or compared by `test`. Bisimilarity comparison may ignore order only
when the test declares the result as a nondeterministic multiset observation.

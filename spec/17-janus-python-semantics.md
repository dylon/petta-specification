# 17 - Janus Python Semantics

## 17.1 Python Process State [N]

PeTTa uses SWI Janus in the same OS process as SWI-Prolog. The Python state is
process-global:

| State component   | Rule                                                                                                                        |
|-------------------|-----------------------------------------------------------------------------------------------------------------------------|
| `sys.modules`     | Python imports are cached by module name. Re-importing returns the cached module unless Python import machinery reloads it. |
| `sys.path`        | PeTTa `.py import!` appends the module directory to `sys.path`. The append persists.                                        |
| Python globals    | Module globals and `builtins` assignments persist across PeTTa calls in the same process.                                   |
| Object references | Janus object references preserve Python object identity while the reference is live.                                        |
| GIL/threading     | Python execution follows Python's interpreter and GIL rules when called from SWI worker threads.                            |
| stdout/stderr     | Python writes to stdout/stderr become process stream effects.                                                               |

Janus state is not rolled back by Prolog backtracking or PeTTa transactions.
The underlying SWI predicate is `py_call/2` or `py_call/3`, selected by the
source wrapper.

## 17.2 `py-call` Dispatch [N]

PeTTa `py-call` receives a list `[Spec | Args]`.

| Spec shape        | Call target                                                                                                                                               |
|-------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------|
| `.method`         | First PeTTa argument is the Python object; remaining PeTTa arguments are method arguments. If no receiver argument is present, the clause fails normally. |
| `module.function` | Calls `function` from imported Python module `module`, but only for exactly one dot according to SWI `atomic_list_concat([Module, Function], '.', Spec)`. |
| `name`            | Calls Python `builtins.name`.                                                                                                                             |

Before dispatch, PeTTa converts a string spec to an atom. The spec must be an
atom after conversion. Python exceptions propagate as Prolog exceptions unless
the PeTTa expression is wrapped in `(catch ...)`.

An empty spec list has no matching `py-call` clause and fails normally. A
scalar non-list argument, such as `(py-call 1)`, also has no matching
two-argument `py-call` clause and fails normally. A list spec that is neither
an atom nor a string, such as `(py-call (1))`, reaches `must_be(atom, Spec)`
and throws a SWI `type_error(atom, Spec)`. Specs with more than one dot, such
as `os.path.join`, are not nested module paths in current PeTTa; after the
one-dot parse fails, PeTTa treats the full atom as a builtin name.

Because `py-call` is also a registered function and the source defines
`'py-call'/3` as `(SpecList, Result, Opts)`, a two-input PeTTa smart-dispatch
call reaches `py-call(SpecList, SuppliedSecondArg, Out)`. The hidden PeTTa
output is therefore passed as the Janus options argument, not as the result
slot, and current SWI/Janus commonly raises an options instantiation/type error
for this mode.
Calls with three or more PeTTa inputs have no visible `py-call/(N+1)` source
predicate in the pinned implementation and therefore fall through smart
dispatch as a partial closure, for example `(partial py-call (...))`.

## 17.3 Conversion Rules [N]

Janus conversion is the PeTTa Python FFI boundary:

| Prolog/PeTTa value   | Python value                                                                                                                         |
|----------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| Integer              | Python `int`.                                                                                                                        |
| Float                | Python `float`.                                                                                                                      |
| Atom                 | Python `str` when passed as text-like data; callable specs are parsed by PeTTa before Janus call construction.                       |
| String               | Python `str`.                                                                                                                        |
| `true` / `false`     | Python `True` / `False` when Janus applies boolean conversion; otherwise atoms remain strings according to Janus conversion context. |
| Proper list          | Python list or tuple-compatible sequence according to Janus argument conversion.                                                     |
| Dict term from Janus | SWI dict by default when keys are representable.                                                                                     |
| Python `None`        | SWI compound sentinel `@none`, displayed by PeTTa as `(@ none)`.                                                                     |
| Python object        | SWI Janus object reference term.                                                                                                     |

Return conversion uses Janus defaults: strings normally become SWI atoms unless
Janus options request strings; dicts normally become SWI dicts when possible;
basic `int`, `float`, `str`, tuple, booleans, and `None` are converted rather
than returned as opaque object references.

Boolean and sentinel return display is Janus/SWI-specific. In the pinned PeTTa
observation, `(py-call (bool 0))` prints as `(@ false)`, not the PeTTa atom
`false`, and Python `None` prints as `(@ none)`.

## 17.4 `.py import!` [N]

When `import!(Space, File)` receives a `.py` path:

1. Resolve the path relative to `working_dir/1`.
2. Compute the directory and module base name.
3. Append the directory to Python `sys.path`.
4. Call Python `__import__(ModuleName)`.
5. Return `true` on success.

The `Space` argument is ignored for Python imports. Import exceptions are
caught by PeTTa `import!` and converted to branch failure. The preceding
`sys.path` append is not rolled back when `__import__` fails.

## 17.5 Python Wrapper API [N]

`python/petta.py` initializes Janus, consults PeTTa Prolog files once, and
calls helper predicates. The wrapper mutates process-global Prolog state:

| Wrapper action      | Effect                                                                                                                                                                                                                                                                                                                                                                                                                                            |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Consult PeTTa files | Loads parser, translator, spaces, builtins, and helper predicates.                                                                                                                                                                                                                                                                                                                                                                                |
| Set `working_dir`   | `load_metta_file` retracts prior `working_dir/1` facts and asserts the file directory; `process_metta_string` leaves the current `working_dir/1` facts unchanged.                                                                                                                                                                                                                                                                                 |
| Silent mode         | `maybe_enable_silent(false)` asserts `silent(true)`; this persists until explicitly changed by later Prolog state mutation.                                                                                                                                                                                                                                                                                                                       |
| MORK argv           | If `mork_ffi/target/release/libmork_ffi.so` exists under the selected PeTTa path, the wrapper changes cwd to the PeTTa path, imports `janus_swi`, restores the original cwd only after that import succeeds, and calls `set_prolog_flag(argv, ['mork'])` before consulting PeTTa. No public Python constructor argument selects this mode. If the import raises before cwd restoration, the Python process cwd remains changed to the PeTTa path. |

A Python API implementation claiming PeTTa semantics preserves process state
across calls in the same Python process unless it explicitly starts a fresh
SWI/Janus runtime.

The helper builds Prolog query text for `run_metta_helper/4` using a raw
single-quoted argument interpolation. Apostrophes and Prolog escape sequences in
wrapper arguments are therefore parsed by SWI as part of that query text and can
cause parse failure or different argument terms.

## 17.6 Hyperon/Python HE Bridge [N under `python-ffi` + Hyperon]

`python/HE/pettamorph.py` registers a Hyperon operation atom named `petta`.
This is not used by the PeTTa CLI, but it is bundled Python surface and is
included in `spec/generated/python-he-atoms.md`.

At import time, `pettamorph.py`:

1. records the original Python cwd;
2. appends the parent of that cwd to `sys.path`;
3. changes cwd to `../PeTTa/python`;
4. imports `PeTTa` from `python/petta.py`, constructs one process-global
   `PeTTa()` instance, and restores the original cwd only after those steps
   complete successfully. There is no `finally` guard; import or constructor
   failure leaves cwd changed.

The registered `petta` operation converts its single Hyperon argument with
Python `str`. The wrapper code attempts to prefix a leading apostrophe only
when the argument object itself is exactly the `SymbolAtom` class object; normal
instances therefore use plain `str(arg)`.

`call_petta` behavior:

- if the string begins with `"`, it strips the first and last characters before
  further processing;
- if the resulting string ends with `.metta`, it loads
  `orig_cwd + "/" + expression` through `PeTTa.load_metta_file` and returns
  Hyperon `True`;
- otherwise, if the expression does not begin with `(=`, it prepends `!` and
  calls `PeTTa.process_metta_string`;
- expressions beginning with `(=` are processed as definitions and return
  Hyperon `True`;
- other expression results are joined as text and parsed as
  `(superpose (<result> ...))` by Hyperon's `SExprParser`.

All process-global state, cwd/sys.path effects, Janus effects, PeTTa dynamic DB
state, and result parsing failures follow the Python wrapper and Hyperon host
semantics.

## 17.7 LLM and External Python Libraries [N]

`lib_llm.metta` and `lib_llm.py` are under `llm` and `python-ffi` gates. They
can mutate Python `builtins`, instantiate API clients, store client objects in
PeTTa non-backtrackable state, call remote services, and parse remote outputs
with PeTTa `sread`.

Importing `lib_llm.metta` first imports `lib_llm.py`, then assigns helper
functions into Python `builtins`, and then initializes `&openai_client` with
`openai.OpenAI` from PeTTa. OpenRouter calls are stateless helper functions in
`lib_llm.py`. If an import-time dependency such as `openai` is absent,
`import!` can fail after earlier Janus/Python state changes have already
occurred. These partial effects follow the same non-rollback rule as other
`import!` effects.

Their semantics are:

1. Local Python/Janus conversion and state mutation follow this chapter.
2. Network/API calls create external-service effects with request target,
   success/failure, returned text/embedding value, and exception status.
3. API keys, model availability, network timing, and provider responses are
   external inputs to the observation.

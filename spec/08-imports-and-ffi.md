# 08 - Imports, FFI, and Feature Gates

## 8.1 Ordinary `import!` [N]

`import!(Space, File)` catches all exceptions and fails on import error. Its
filesystem, Python, and loading effects are specified by `spec/16` and
`spec/17`. The catch is not a transaction: effects that happen before the
failure are retained. In particular, non-Python imports process forms
sequentially and can leave earlier assertions, compiled clauses, stdout, or
filesystem effects in place when a later form fails; `.py` imports append a
directory to Python `sys.path` before the module import is attempted, and that
append persists even if `__import__` then fails.

If `File` ends in `.py`, PeTTa:

1. resolves it relative to `working_dir`;
2. appends its directory to Python `sys.path`;
3. imports the module by base name through Janus.

Otherwise PeTTa resolves `File` as either the supplied path or
`working_dir/File`, ensures `.metta` extension, checks the file exists, and
loads it into `Space`.

## 8.2 Library Path Resolution [N]

`library(X, Path)` enumerates `LibPath/X` for every current `library_path/1`
fact in Prolog clause order. `library(X, Y, Path)` enumerates
`LibPath/../X/Y` for every current `library_path/1` fact. PeTTa initializes
the stack with the repository `lib` directory; `git-import!` prepends new clone
directories with `asserta(library_path(LocalDir))`, so later imports try those
new paths first.

When a caller passes `(library X)` as the file expression to `import!`, the
`library/2` nondeterminism is produced before the generated `import!/3` goal is
called. The cut inside `importer_helper/2` commits only within one concrete
candidate path; it does not cut outer `library/2` choices. Therefore
backtracking or `collapse` over `import!` can import multiple existing library
candidates from different `library_path/1` entries.

This is Prolog predicate behavior, not a MeTTa module-system namespace.

## 8.3 Static Import [N under `static-import`]

`static-import!(Space, File)` loads precompiled `.qlf` if present, compiles
`.pl` to `.qlf` if present, or converts a `.metta` data file to a Prolog file,
compiles it, and consults the `.qlf`.

The exact path rule is source-defined:

1. `style_check(-discontiguous)` is applied.
2. `File` is converted with `atom_string(File, SFile)`.
3. `working_dir(Base)` is read.
4. PeTTa constructs `Base/SFile.qlf`, `Base/SFile.pl`, and
   `Base/SFile.metta`.
5. If the `.qlf` exists, it is consulted.
6. Else if the `.pl` exists, it is qcompiled and the `.qlf` is consulted.
7. Else the `.metta` file is converted to `.pl`, qcompiled, and the `.qlf` is
   consulted.

The converter is line-oriented raw text processing, not PeTTa parsing. For
each line it strips the first and last character, replaces `(` with `[`,
replaces `)` with `]`, replaces every space byte with `,`, and writes the
result as a Prolog fact for `Space`. It is intended for one static datum per
line, not arbitrary PeTTa programs. Blank lines fail conversion; comment lines
are not comments to the converter and are transformed as data after first/last
character stripping; spaces inside source strings are still replaced with
commas. Malformed or missing `.metta` inputs can raise SWI file/string
exceptions, which propagate unless the caller wraps the call in PeTTa `catch`.

## 8.4 SWI Module Import [N under `prolog-ffi`]

`use-module!(Module)` calls SWI `use_module(library(Module))` and returns
`true` on success. Module load errors propagate as SWI exceptions unless caught
by PeTTa `catch`.

## 8.5 Git Import [N under `git-import`]

`git-import!` clones a repository into a local base directory if absent,
optionally runs a build command through `sh`, and prepends the clone to
`library_path`.

The arities are:

- `(git-import! GitPath)` -> `BuildCmd = ''`, `BaseDir = './repos'`;
- `(git-import! GitPath BuildCmd)` -> `BaseDir = './repos'`;
- `(git-import! GitPath BuildCmd BaseDir)` -> explicit base directory.

If `BaseDir` does not exist, PeTTa creates it with `make_directory_path`. The
local clone directory is derived by splitting `GitPath` on `/` and `:`, taking
the last component, and stripping a trailing `.git`. If the local directory is
absent, PeTTa runs:

`process_create(path(git), ['clone','--depth','1',GitPath,LocalDir], Pipes)`.

The stdout and stderr pipes are read and closed. If `BuildCmd` is neither `''`
nor `""`, PeTTa runs `process_create(path(sh), [BuildCmd], [cwd(LocalDir), ...])`.
This is not `sh -c BuildCmd`; the build command is passed as a single argv item
to `sh` by the pinned source.

If the derived local directory already exists, PeTTa skips clone and build and
still prepends that directory to `library_path`.

The clone path is intentionally stateful. Fresh-clone behavior creates the base
directory when absent, prints `What <BaseDir>` before that creation, prints
`Cloning <GitPath> into <LocalDir>` before invoking `git clone`, reads and
closes clone stdout/stderr pipes, and runs the build step only on that fresh
clone path. Existing local directories skip both clone and build, including any
build error that would have occurred on a fresh clone.

Child process failure follows SWI `process_create/3`. Because the source does
not request a `process(PID)` handle or explicitly inspect exit status, a
nonzero `git clone` or `sh BuildCmd` can raise a host process exception before
the subsequent pipe `read_string`/`close` code runs. If this happens, earlier
filesystem/stdout effects remain, while `library_path(LocalDir)` is not
prepended because control does not reach the final `asserta/1`.

Network, filesystem, and build side effects are part of the feature gate and
must be isolated from base conformance tests.

## 8.6 Python FFI [N under `python-ffi`]

`py-call` accepts a list whose first item is a call spec:

- `.method` calls a method on the first argument object;
- `module.function` calls a function in a module when the spec has exactly one
  dot according to SWI `atomic_list_concat([Module, Function], '.', Spec)`;
- bare `function` calls Python `builtins.function`.

Arguments are passed through the Janus conversion rules in `spec/17`. Return
values are Janus-converted Prolog terms and then PeTTa terms. Python
exceptions propagate as Prolog exceptions unless captured by PeTTa `catch`.
Empty spec lists fail. A scalar non-list argument such as `(py-call 1)` has no
matching two-argument `py-call` clause and fails normally. A list whose spec is
non-atom/non-string, such as `(py-call (1))`, reaches `must_be(atom, Spec)` and
throws a SWI type error. A `.method` spec with no receiver also fails normally
because the argument list cannot be unified with `[Obj|Rest]`. Specs with more
than one dot, such as `os.path.join`, do not name nested modules; after the
one-dot parse fails, PeTTa treats the whole atom as a Python builtin name and
Janus raises the corresponding builtin-existence exception.

Two-input PeTTa calls such as `(py-call (len (a b)) ())` are not an explicit
result-checking mode. Smart dispatch reaches source predicate `'py-call'/3`
with arguments `(SpecList, SuppliedSecondArg, HiddenOutput)`, so the hidden
output is passed to Janus as the options argument and Janus options errors are
observable.
Calls with three or more PeTTa inputs have no matching `py-call/(N+1)` source
predicate and fall through as partial closures.

## 8.7 Optional Backends and Libraries [N]

Optional bundled library and backend gates are listed in `spec/00` and
`spec/14`, including `mork`, `mm2`, `spaces-extra`, `vector`,
`combinatorics`, `datastructures`, `roman`, `patrick`, `faiss`, `pln`,
`nars`, and `llm`. Their base specification requirement is:

- import behavior must follow `spec/08`;
- any public symbols supplied by a gate must be listed in `spec/B-symbols.md`
  when the gate is claimed;
- tests for these gates must be skipped unless the gate is declared.

The base PeTTa profiles do not require network services, external model APIs,
or optional native libraries.

All optional backend effects still use the event classes in `spec/16`; feature
gates control availability, not whether behavior is specified.

# 02 - Atoms and Runtime Representation

## 2.1 PeTTa Term Domain [N]

The PeTTa runtime term domain is the subset of SWI-Prolog terms reachable from
`sread/2`, translation, builtins, imports, and host FFI:

```text
Term ::= Var
       | Number
       | String
       | Atom
       | ProperList(Term*)
       | ImproperList(Term, Term)
       | CyclicTerm(RationalTree)
       | Compound(Functor, Term*)
       | Partial(Functor, BoundArgs)
       | AttributedVar(Var, Attributes)
```

`Partial(Functor, BoundArgs)` is represented by the compound term
`partial(Functor, BoundArgs)` and is created by dispatch when a registered
function is called with too few arguments.

Cyclic/rational-tree terms are reachable because SWI unification runs with the
host `occurs_check` setting and PeTTa exposes list construction and unification.
Some translator paths reject cyclic outputs with `cyclic_term/1`, for example
runtime `reduce/2` and ordinary `match` output checks, but this is not a global
term-domain exclusion. A cyclic term that reaches `swrite` can make printing
diverge or exhaust host resources.

## 2.2 Meta-Type Classification [N]

`get-metatype` classifies terms in this order:

| Predicate                   | Result       |
|-----------------------------|--------------|
| `var(X)`                    | `Variable`   |
| `number(X)`                 | `Grounded`   |
| `string(X)`                 | `Grounded`   |
| `X == true` or `X == false` | `Grounded`   |
| `atom(X), fun(X)`           | `Grounded`   |
| `is_list(X)`                | `Expression` |
| `atom(X)`                   | `Symbol`     |
| otherwise                   | fail         |

Registered function symbols therefore have metatype `Grounded`, not `Symbol`.
This is a PeTTa-vs-HE semantic difference.

Compound host terms, partial closures, improper lists, and attributed variables
that do not satisfy one of the rows above are not assigned a fallback metatype by
current PeTTa. A direct `get-metatype` call on such a term fails and removes the
current branch.

## 2.3 Equality [N]

PeTTa exposes several equality predicates:

| Symbol   | Source predicate      | Semantics                                                                                                                                                                                                                           |
|----------|-----------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `==`     | `A == B`              | Prolog term identity without binding variables.                                                                                                                                                                                     |
| `!=`     | negated `==`          | `false` when `A == B`, else `true`.                                                                                                                                                                                                 |
| `=`      | `A = B`               | Prolog unification, may bind variables.                                                                                                                                                                                             |
| `=?`     | `\+ \+ A=B`           | unifiability test without retaining bindings.                                                                                                                                                                                       |
| `=alpha` | `A =@= B`             | Registered PeTTa variant/alpha equality.                                                                                                                                                                                            |
| `=@=`    | source predicate only | Defined as a Prolog predicate in `src/metta.pl`, but not registered in the initial `fun/1` list. A PeTTa expression headed by `=@=` is therefore data or a partial/dynamic dispatch artifact unless the symbol is later registered. |

The `test/3` helper uses `=@=` and exits the process with code `1` on
failure. `assert/2` calls a generated Prolog goal and exits on failure.

## 2.4 Lists and Expressions [N]

Proper Prolog lists are PeTTa expressions. `()` and `[]` are the same runtime
term. The builtins `cons`, `cons-atom`, `decons`, and `decons-atom` expose
Prolog list construction/deconstruction:

| Call                   | Result behavior |
|------------------------|-----------------|
| `(cons H T)`           | `[H\|T]`        |
| `(cons-atom H T)`      | `[H\|T]`        |
| `(decons-atom [H\|T])` | `[H,T]`         |
| `(car-atom [H\|_])`    | `H`             |
| `(cdr-atom [_\|T])`    | `T`             |

Calls whose Prolog pattern does not match fail. In a translated runnable,
failure removes that nondeterministic branch rather than producing a HE-style
`Error` or `NotReducible` atom, unless captured by `catch`.

## 2.5 Variable Identity [N]

PeTTa source variables are Prolog variables. Identity is Prolog variable
identity. Reusing a variable name in the same parsed form reuses the same
Prolog variable. The same textual variable name in a different parsed form is
not the same runtime variable unless later unified through program execution.

Printing variables exposes SWI-Prolog variable names such as `$_2724`; these
names are not semantically meaningful for bisimilarity.

## 2.6 Function Symbols [N]

`fun/1` is the registry of callable MeTTa symbols. Symbols become registered by:

- the initialization list in `src/metta.pl`;
- parsing a top-level equation `(= (F ...) Body)`;
- `(add-atom Space (= (F ...) Body))`;
- `import_prolog_function`;
- generated lambdas and specializations.

Being registered changes dispatch and metatype behavior. A symbol that is not
registered is data when it appears at expression head, unless it is reached via
dynamic dispatch through a variable/partial function.

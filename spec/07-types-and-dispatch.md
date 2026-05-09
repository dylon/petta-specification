# 07 - Types and Dispatch

## 7.1 Type Facts [N]

Type declarations are ordinary space atoms of shape `(:, Term, Type)` stored in
`&self` or another space. `get-type` queries them through `match('&self',
[':', X, T], T, _)`.

## 7.2 `get-type` [N]

`get-type(X, T)` runs `get_type_candidate(X, T)` under Prolog soft-cut `*->`.
If the candidate goal has at least one answer, PeTTa returns all answers
produced by that candidate goal on backtracking. If it has no answer, PeTTa
returns `%Undefined%`.

Candidate clause order:

1. number -> `Number`;
2. variable -> succeeds for any requested type;
3. string -> `String`;
4. `true` -> `Bool`;
5. `false` -> `Bool`;
6. function type derived from expression head and argument types;
7. list type obtained by mapping `get-type` over elements;
8. explicit `(: X T)` fact in `&self`.

Because the variable candidate succeeds with an anonymous type argument, a
one-argument PeTTa call such as `(get-type $x)` returns an unbound Prolog
variable as the displayed type. When the caller requests a concrete type, the
same candidate can make checks involving unbound Prolog variables permissive.

Multiple explicit `(: X T)` facts produce multiple `get-type` answers. Lists and
function type derivation can also produce multiple answers through the
backtracking behavior of their component `get-type` calls.

## 7.3 Function Type Derivation [N]

For expression `[F|Args]`, `get_function_type` searches `&self` for
`(: F (-> ArgTypes... ReturnType))`, then requires every argument to have the
corresponding type. The result type is `ReturnType`.

Multiple type declarations can create multiple dispatch branches in smart
dispatch. Branch order follows space match order.

Current PeTTa does not filter smart-dispatch declarations to arrow type chains
before constructing branches. A non-arrow fact such as `(: f Foo)` is still
collected as a candidate for calls headed by `f`; the branch then fails the
`TypeChain = [->|Xs]` destructuring step. This is observable as branch failure or
translation failure, not as an ordinary unrelated type fact.

## 7.4 Typed Smart Dispatch [N]

When smart dispatch sees type declarations for a function:

- expected `Expression` arguments are passed as raw data without translation;
- expected `%Undefined%` and `Atom` arguments are translated but not checked;
- other arguments are translated and checked by `get-type` or `get-metatype`;
- output is checked against the declared output type unless the output type is
  `%Undefined%` or `Atom`.

Typed dispatch is a PeTTa compile-time dispatch mechanism, not HE's
bidirectional type system.

The automatic-dispatch path has already attempted ordinary argument translation
before the typed branch applies the `Expression` pass-as-data rule. Translation
side effects from that preliminary pass can leak, and translation failures such
as static `(superpose ())` can prevent an otherwise raw `Expression` argument
from reaching the typed branch.

`lib_builtin_types.metta` is not a complete type environment for every native
registered symbol. Importing it gives declarations for selected operators, but
missing native declarations still produce structural/list-derived or
`%Undefined%` candidates through the ordinary `get-type` rules.

## 7.5 Meta-Type Difference from HE [N]

PeTTa classifies registered atom symbols as `Grounded`. HE classifies ordinary
symbols independently from whether they are executable tokens. This affects
`get-metatype`, type dispatch, and tests that inspect symbol kinds.

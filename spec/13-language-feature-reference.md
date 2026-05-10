# 13 - Exhaustive Language Feature Reference

This chapter gives an individual rule for each parse-time, translation-time,
and runtime language feature.

## 13.1 Parse-Time Features [N]

| Feature                   | Source predicate         | Complete behavior                                                                                                            |
|---------------------------|--------------------------|------------------------------------------------------------------------------------------------------------------------------|
| Comment stripping         | `strip/3`                | Removes `;` to newline only outside quote state. Quote state toggles on raw `"`.                                             |
| Top-level runnable marker | `top_forms//2`           | Optional `!` before `(` marks form runnable. `!` elsewhere is ordinary token data.                                           |
| Balanced form reading     | `grab_until_balanced//6` | Counts parentheses outside raw quote state until depth zero; escaped quotes are not interpreted during this collection pass. |
| Function detection        | `parse_form/2`           | Only non-runnable `(= (F ...) Body)` with atom `F` is a function form.                                                       |
| Shared variable names     | `var_symbol//3`          | Same `$name` inside one parsed form shares a Prolog variable.                                                                |
| Anonymous variables       | `$_`                     | Always fresh and not stored in parser variable environment.                                                                  |

## 13.2 Translation-Time Features [N]

| Feature                | Source predicate              | Complete behavior                                                                                                                                                                                                                                                              |
|------------------------|-------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Head-first translation | `translate_expr/3`            | The expression head is translated before dispatching on `HV`.                                                                                                                                                                                                                  |
| Stream rewrites        | `safe_rewrite_streamops/2`    | Rewrites only compound list terms whose head is an atom.                                                                                                                                                                                                                       |
| Translator rules       | `translator_rule/1`           | Compile-time hook selected after head translation and before built-in special forms.                                                                                                                                                                                           |
| Smart dispatch         | `build_call_or_partial/6`     | Chooses specialization, direct call, or partial closure.                                                                                                                                                                                                                       |
| Typed dispatch         | `typed_functioncall_branch/8` | One Prolog disjunct per `(: F TypeChain)` fact; non-arrow facts are not filtered before branch construction. `Expression` arguments are passed as data in the typed branch, but preliminary ordinary argument translation has already performed translation-time side effects. |
| Data-term evaluation   | `eval_data_term/3`            | Function-headed nested lists inside data are translated.                                                                                                                                                                                                                       |
| Partial closures       | `partial(F, Args)`            | First-class runtime terms consumed by `reduce` and smart dispatch.                                                                                                                                                                                                             |
| Specialization         | `specializer.pl`              | May assert new functions and type facts during call translation.                                                                                                                                                                                                               |

## 13.3 Runtime Features [N]

| Feature                | Complete behavior                                                                                                                         |
|------------------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| Branching              | Prolog disjunction and choice points as specified in `spec/15`.                                                                           |
| Branch removal         | Prolog failure under `spec/15`; no explicit atom is produced.                                                                             |
| Reification            | `collapse` uses `findall` as specified in `spec/15.4`.                                                                                    |
| Cut                    | PeTTa `cut` emits Prolog `!`, committing according to `spec/15.3`.                                                                        |
| Transactions           | PeTTa `transaction` is governed by `spec/16.2`.                                                                                           |
| Mutexes                | PeTTa `with_mutex` is governed by `spec/16.3`.                                                                                            |
| Parallelism            | `hyperpose` uses SWI `concurrent_and` as specified in `spec/16.4`.                                                                        |
| Dynamic spaces         | Spaces are dynamic predicates named by atoms such as `&self`.                                                                             |
| Dynamic compiler state | `fun/1`, `arity/2`, `translated_from/2`, `translator_rule/1`, `ho_specialization/2`, and `nb_setval` metadata are mutable semantic state. |
| Forward registration   | The first parse pass registers all top-level function heads and arities before runnable forms execute.                                    |

## 13.4 Observable Differences from a Pure Rewriting Semantics [N]

PeTTa language features are not referentially transparent:

- translating an expression may mutate the function registry;
- evaluating a quoted term later with `eval` may compile new clauses;
- matching `&self` can observe generated specialization/type facts;
- `test` and `assert` terminate the process on failure;
- branch failure erases computations unless side effects already happened;
- SWI host predicates may bind variables, throw, write output, or mutate
  global process state.

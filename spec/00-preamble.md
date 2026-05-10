# 00 - Preamble

## 0.1 Scope

This specification defines the observable semantics of PeTTa as implemented by
`../PeTTa/` at commit `16e92b4ed44be144148de1c810155b9d03e57427`.

The target behavior is current PeTTa behavior. The spec therefore follows:

- the DCG parser and printer in `src/parser.pl`;
- top-level form processing in `src/filereader.pl`;
- space storage and matching in `src/spaces.pl`;
- translation and dispatch in `src/translator.pl`;
- higher-order specialization in `src/specializer.pl`;
- builtins, state, imports, and FFI predicates in `src/metta.pl`;
- the Python wrapper behavior in `python/petta.py` and `python/helper.pl`;
- auxiliary `.metta` files under `python/` and vendored `.metta` files under
  `repos/` as generated audit inventories, not as native builtin definitions.

This document is comparable in role to `../metta-specification/`, but PeTTa is
not modeled as the MeTTa HE stack-machine interpreter. PeTTa's semantic machine
is a source-to-Prolog translation followed by SWI-Prolog execution.

## 0.2 Normative Labels

Paragraphs marked **[N]** are normative. Paragraphs marked **[I]** are
informative. Unmarked paragraphs in `spec/01` through `spec/17` are normative
by default. Appendices are informative unless explicitly marked **[N]**.

## 0.3 Profiles

PeTTa implementations declare one primary profile and zero or more feature
gates.

| Profile           | Required behavior                                                                                                                                                                                  |
|-------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `PeTTa-Kernel`    | Parser/printer, top-level forms, atom representation, space storage, matching, translation semantics, smart dispatch, basic nondeterminism, and top-level observations.                            |
| `PeTTa-Core`      | `PeTTa-Kernel` plus the complete source semantics of every builtin registered by `src/metta.pl` at load time and the default `lib_builtin_types.metta` type declarations when explicitly imported. |
| `PeTTa-HE-Compat` | `PeTTa-Core` plus `lib/lib_he.metta` behavior, specified as a compatibility library rather than native HE kernel semantics.                                                                        |

Feature gates constrain availability in portable conformance runs. They do not
remove the obligation to specify the pinned source behavior. In particular,
native symbols that expose arbitrary Python, Prolog, filesystem, process, or
network effects are specified in this document, but tests that exercise those
optional effects must declare the corresponding gate. Core host-dependent
surfaces such as random, time, argv, and stdin remain part of `PeTTa-Core`;
their tests use host-dependent classifications rather than feature gates.

Feature gates:

| Gate             | Source                                                | Meaning                                                                                              |
|------------------|-------------------------------------------------------|------------------------------------------------------------------------------------------------------|
| `python-ffi`     | `src/metta.pl`, `python/petta.py`                     | Janus Python calls and Python wrapper API.                                                           |
| `prolog-ffi`     | `src/metta.pl`, `lib/lib_import.pl`, `lib/lib_zar.pl` | Prolog predicate registration, assertion, retraction, module loading, command-line predicates.       |
| `static-import`  | `lib/lib_import.pl`                                   | `.metta` to Prolog/QLF static data import.                                                           |
| `git-import`     | `lib/lib_import.pl`                                   | Network clone and build of external libraries.                                                       |
| `mork`           | `run.sh`, `build.sh`, `python/petta.py`               | Optional MORK atomspace backend and wrapper argv adjustment when the MORK shared library is present. |
| `mm2`            | `lib/lib_mm2.metta`                                   | MM2 helper syntax and optional MORK/MM2 integration.                                                 |
| `spaces-extra`   | `lib/lib_spaces.metta`                                | Extra helper predicates over PeTTa spaces.                                                           |
| `vector`         | `lib/lib_vector.metta`                                | Vector helper library.                                                                               |
| `combinatorics`  | `lib/lib_combinatorics.metta`                         | Range, selection, and combinatoric helper library.                                                   |
| `datastructures` | `lib/lib_datastructures.metta`                        | Queue and set-like helper library.                                                                   |
| `roman`          | `lib/lib_roman.metta`                                 | Higher-order/list helper library.                                                                    |
| `patrick`        | `lib/lib_patrick.metta`                               | Compose/iterate/translator-rule helper library.                                                      |
| `faiss`          | external library imports                              | Optional vector-space behavior.                                                                      |
| `pln`            | `lib/lib_pln.metta`                                   | PLN library semantics.                                                                               |
| `nars`           | `lib/lib_nars.metta`                                  | NARS library semantics.                                                                              |
| `llm`            | `lib/lib_llm.metta`, `lib/lib_llm.py`                 | LLM helpers and external API calls.                                                                  |

## 0.4 Notation

The spec uses these metavariables:

| Name        | Ranges over                                                         |
|-------------|---------------------------------------------------------------------|
| `t, u, v`   | PeTTa terms, represented at runtime as Prolog terms.                |
| `S`         | PeTTa source text.                                                  |
| `F`         | a PeTTa function symbol / registered Prolog predicate name.         |
| `Args`      | a sequence of PeTTa argument terms.                                 |
| `G`         | a Prolog goal generated by translation.                             |
| `Gs`        | a list of Prolog goals.                                             |
| `Out`       | the output term produced by translating or executing an expression. |
| `Space`     | an atomspace name, represented as a Prolog atom such as `&self`.    |
| `Obs`       | an observable run result as defined in `spec/09`.                   |
| `HostState` | SWI/WAM-style state as defined in `spec/15`.                        |
| `Effect`    | structured effect event as defined in `spec/16`.                    |

Judgments:

| Judgment                    | Meaning                                                           |
|-----------------------------|-------------------------------------------------------------------|
| `parse(S) => t`             | Source text parses to PeTTa runtime term `t`.                     |
| `print(t) => S`             | Runtime term prints to PeTTa surface text `S`.                    |
| `Space |= t`                | Term `t` is stored in `Space`.                                    |
| `match(Space, p, b) => r`   | Space match with pattern `p` and body `b` can produce result `r`. |
| `translate(t) => (Gs, Out)` | `translate_expr(t, Gs, Out)` succeeds.                            |
| `run(P) => Obs`             | Running program `P` produces observation `Obs`.                   |

## 0.5 Versioning

Changes to this spec follow semantic versioning. Any change that alters the
observable behavior required of a conforming PeTTa implementation is a major
change. Adding a new feature gate or tests is a minor change. Clarifications
and source-map corrections are patch changes.

## 0.6 Relationship to MeTTa HE

MeTTa HE is the comparison target, not PeTTa's execution model. HE evaluates by
an interpreter over atoms, bindings, spaces, and kernel continuations. PeTTa
evaluates by translating MeTTa-like source to Prolog clauses/goals and running
the SWI/WAM-style host semantics in `spec/15` through `spec/17`.

The normative bridge to HE is observational, not structural: PeTTa and HE are
compared by the observations in `spec/09` and the bisimilarity criterion in
`spec/10`.

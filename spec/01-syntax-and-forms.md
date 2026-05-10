# 01 - Syntax and Top-Level Forms

## 1.1 Source Preprocessing [N]

PeTTa file input is read by SWI `read_file_to_string/3` with the host stream
options supplied by current PeTTa, namely an empty option list. Encoding
therefore follows SWI/default stream behavior for the process. Before top-level
parsing, `strip/3` removes comments beginning with `;` outside the current raw
quote state. A semicolon encountered while raw quote state is active is data.

`strip/3` tracks quote state by toggling on each `"` byte. It does not
interpret escaped quotes while stripping; the parser later handles string
escapes. The current behavior is therefore the normative behavior for the
pinned commit.

Because raw quote state does not understand escapes, `\"` toggles quote state
during stripping. A later semicolon after that escaped quote can therefore start
a comment even though `string_lit//1` would treat the escaped quote as data.

## 1.2 Top-Level Form Collection [N]

Top-level forms are collected by `top_forms//2`:

- optional whitespace and comments may precede any form;
- a form may optionally begin with `!`;
- without `!`, the next nonblank character must be `(`;
- with `!`, the runnable marker syntax is exactly immediate `!(` after
  stripping; whitespace between `!` and `(` is a syntax error;
- the form ends when parentheses rebalance to depth zero outside raw quote
  state;
- `!` classifies the form as runnable; absence of `!` classifies it as a
  stored form.

Top-level tokens not beginning with `(` or `!(` are syntax errors. A missing
closing parenthesis is a syntax error. `grab_until_balanced//6` toggles string
state on every raw `"` byte while collecting a top-level form; escaped quotes
are not interpreted until the later S-expression parser stage.

## 1.3 S-Expression Parser [N]

`sread/2` parses one S-expression with `sexpr//3`.
The input to `sread/2` is first converted with SWI `atom_string/2`, so atoms,
strings, and numbers are accepted as parser input. An unbound parser input
throws SWI `instantiation_error`. Non-text structured inputs such as `()` can
reach the parse-error branch and produce
`syntax_error('Parse error in form: []')`.
The `phrase/2` call must consume the entire converted input. Trailing nonblank
tokens or a second form, such as `a b` or `(a) (b)`, make `sread/2` throw the
same `syntax_error('Parse error in form: ...')` failure branch.

The term grammar is:

```text
term ::= string
       | "(" term* ")"
       | number
       | variable
       | atom

variable ::= "$" token
atom     ::= token
token    ::= one or more characters except space, tab, CR, LF, "(" or ")"
```

Numbers are parsed by SWI-Prolog `dcg/basics:number//1`. `True` maps to
`true`; `False` maps to `false`. Other atom tokens become Prolog atoms.

The number parser is accepted only when followed by space, tab, CR, LF, `(`,
`)`, or end of input. Tokens such as `1.`, `1_2`, `1a`, `0x10`, and `1/2`
therefore parse as atoms if `number//1` would consume only a prefix. The same
rule applies to infinity/NaN-looking source tokens such as `1.0Inf`,
`-1.0Inf`, and `1.5NaN`: they are ordinary symbols in PeTTa source unless a
host or FFI path supplies an actual SWI numeric infinity/NaN term.

Variables with the same textual name inside one parsed expression share one
Prolog variable. `$_` creates a fresh anonymous Prolog variable each time and
is not added to the parser environment.

List sequencing uses `blanks`, so zero whitespace is allowed where token
boundaries are otherwise clear. For example, a string or nested list may be
immediately followed by the next element.

## 1.4 Strings [N]

Strings are delimited by `"`. Supported escapes in `string_chars//1`:

| Source                 | Runtime character |
|------------------------|-------------------|
| `\n`                   | line feed         |
| `\t`                   | tab               |
| `\r`                   | carriage return   |
| `\X` for any other `X` | `X`               |

Non-special escapes are accepted by dropping the backslash. For example `\q`
parses as `q`.

Raw control characters are accepted inside strings by `string_chars//1`: any
code other than raw `"` and raw `\` is data, including raw LF, CR, tab, and NUL
when the host input stream provides them.

If `string_lit//1` fails, parsing falls through to `atom_symbol//1`. A token
whose first and last raw code are `"` is then converted to a Prolog string by
stripping those two quote bytes without escape processing. This fallback is
observable for malformed quoted tokens such as an escaped final quote: the
token may parse as a string whose body differs from ordinary string-literal
escape semantics instead of raising a syntax error.

## 1.5 Runtime Term Representation [N]

Surface expressions parse to Prolog lists:

| Source    | Runtime term                               |
|-----------|--------------------------------------------|
| `()`      | `[]`                                       |
| `(a b c)` | `[a,b,c]`                                  |
| `($x $x)` | `[X,X]` for one shared Prolog variable `X` |
| `"abc"`   | Prolog string `"abc"`                      |
| `True`    | atom `true`                                |
| `False`   | atom `false`                               |

There is no separate runtime constructor for HE-style symbol, variable,
expression, and grounded atom kinds; PeTTa's atom categories are induced from
Prolog term categories (`var`, `number`, `string`, `atom`, `list`, compound).

## 1.6 Printer [N]

`swrite/2` is the canonical display function:

- variables print as `$` followed by `term_to_atom/2` of the Prolog variable;
- numbers use `number_codes/2`;
- strings are surrounded by `"` and only `"` is escaped on output;
- atoms print as their atom text;
- proper lists print as parenthesized space-separated expressions;
- empty list prints as `()`;
- improper lists print as `(cons H T)`;
- non-list compound terms print as `(Functor Arg...)`.

Observation comparison MUST normalize variable names modulo alpha-equivalence
unless a test explicitly marks variable display as order/significant host text.

`swrite` is canonical observation text, not guaranteed parseable PeTTa source
for every reachable host term. Host-created atoms containing whitespace,
parentheses, or empty atom text are emitted as raw atom text. Runtime strings
with backslashes or control characters are not escaped except for `"`, so
displayed strings containing `\n`, `\t`, `\r`, raw line feed, or other control
characters are not a canonical round-trippable source form. A raw newline in a
displayed string also splits CLI output because `src/main.pl` prints each
`swrite` result with `format("~w~n")`.

## 1.7 Top-Level Form Classification [N]

After parsing:

- `parsed(function, S, [=,[F|Args],Body])` is produced when a non-runnable
  form is an equation whose head has atom function symbol `F`;
- any other non-runnable form is `parsed(expression, S, Term)`, but processing
  can still fail later if the term cannot be stored as a space atom;
- runnable forms are `parsed(runnable, S, Term)`.

Function forms are both stored in the current space and compiled to Prolog
clauses. Expression forms are stored only. Runnable forms are translated as
`(collapse Term)` and executed immediately.

An empty stored expression `()` is parsed as `parsed(expression, ..., [])` but
cannot be stored by `add_sexp/2`, whose source clause requires `[Rel|Args]`.
Processing such a file therefore raises `syntax_error(failed to process form...)`.

Before any top-level form is executed, PeTTa parses the whole input and records
every top-level function head in `fun/1` and `arity/2`. This forward registration
is observable: a runnable form that appears before a later top-level equation can
compile as a direct call because the arity fact already exists, then throw a host
`existence_error` at runtime because the later clause has not yet been asserted.

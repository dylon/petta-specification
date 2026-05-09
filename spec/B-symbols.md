# Appendix B - PeTTa Symbol Catalogue

## B.1 Special Forms [N]

Special forms are recognized by `translate_expr/3` before smart dispatch:

`superpose`, `collapse`, `cut`, `test`, `once`, `hyperpose`, `with_mutex`,
`transaction`, `progn`, `prog1`, `if`, `case`, `let`, `chain`, `let*`,
`sealed`, `forall`, `foldall`, `foldl-atom`, `map-atom`, `filter-atom`,
`|->`, `add-atom`, `remove-atom`, `match`, `translatePredicate`, `call`,
`reduce`, `eval`, `quote`, `catch`.

Stream-op rewrite symbols:

`trace!`, `unique`, `union`, `intersection`, `subtraction`.

## B.2 Initially Registered Core Symbols [N]

The following symbols are registered by `src/metta.pl` at load time:

`superpose`, `empty`, `let`, `let*`, `+`, `-`, `*`, `/`, `%`, `min`, `max`,
`change-state!`, `get-state`, `bind!`, `<`, `>`, `==`, `!=`, `=`, `=?`,
`<=`, `>=`, `and`, `or`, `xor`, `implies`, `not`, `sqrt`, `exp`, `log`,
`cos`, `sin`, `first-from-pair`, `second-from-pair`, `car-atom`, `cdr-atom`,
`unique-atom`, `alpha-unique-atom`, `repr`, `repra`, `parse`, `println!`,
`readln!`, `test`, `assert`, `mm2-exec`, `atom_concat`, `atom_chars`,
`copy_term`, `term_hash`, `foldl`, `first`, `last`, `append`, `length`,
`size-atom`, `sort`, `msort`, `member`, `is-member`, `exclude-item`,
`list_to_set`, `maplist`, `eval`, `reduce`, `import!`, `add-atom`,
`remove-atom`, `get-atoms`, `match`, `is-var`, `is-expr`, `is-space`,
`get-mettatype`, `decons`, `decons-atom`, `py-call`, `get-type`,
`get-metatype`, `=alpha`, `concat`, `sread`, `cons`, `reverse`, `#+`, `#-`,
`#*`, `#div`, `#//`, `#mod`, `#min`, `#max`, `#<`, `#>`, `#=`, `#\=`,
`set_hook`, `union-atom`, `cons-atom`, `intersection-atom`,
`subtraction-atom`, `index-atom`, `id`, `pow-math`, `sqrt-math`,
`sort-atom`, `abs-math`, `log-math`, `trunc-math`, `ceil-math`,
`floor-math`, `round-math`, `sin-math`, `cos-math`, `tan-math`,
`asin-math`, `random-int`, `random-float`, `acos-math`, `atan-math`,
`isnan-math`, `isinf-math`, `min-atom`, `max-atom`, `foldl-atom`,
`map-atom`, `filter-atom`, `current-time`, `format-time`, `library`,
`exists_file`, `import_prolog_function`, `Predicate`, `callPredicate`,
`assertaPredicate`, `assertzPredicate`, `retractPredicate`,
`add-translator-rule!`, `remove-translator-rule!`, `argv`.

## B.3 Feature-Gated Symbols [N]

Some initially registered symbols above expose gated effects even though their
source behavior is specified as part of the pinned core catalogue. `py-call` is
portable only under `python-ffi`; `import_prolog_function`, `Predicate`,
`callPredicate`, `assertaPredicate`, `assertzPredicate`, `retractPredicate`, and
`translatePredicate` are portable only under `prolog-ffi`.

`static-import!`, `use-module!`, `git-import!` are under import/prolog feature
gates. `get_cmdline_args`, `get_cmdline_arg`, `cmdline_arg_count`,
`has_cmdline_args` are provided by `lib_zar.pl` when imported.

Symbols from `.metta` libraries are normative only under their declared gate or
when a conformance test imports the library explicitly.

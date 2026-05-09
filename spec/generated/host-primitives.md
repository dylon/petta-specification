# Generated Host Primitive Inventory

Source: `../PeTTa/src/*.pl`, `../PeTTa/lib/*.pl`, `../PeTTa/python/*.pl`, Prolog FFI targets embedded in `../PeTTa/lib/*.metta` and `../PeTTa/python/**/*.metta`, plus Janus Prolog queries and consult calls in `../PeTTa/python/**/*.py`.

| Primitive | Occurrences | Source files |
| --- | ---: | --- |
| `#<` | 1 | `src/metta.pl` |
| `#>` | 1 | `src/metta.pl` |
| `#=` | 9 | `src/metta.pl` |
| `#\=` | 1 | `src/metta.pl` |
| `absolute_file_name` | 1 | `src/metta.pl` |
| `append` | 88 | `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `abolish` | 1 | `src/specializer.pl` |
| `abs` | 1 | `src/metta.pl` |
| `acos` | 1 | `src/metta.pl` |
| `asserta` | 4 | `lib/lib_import.pl`, `src/metta.pl`, `src/specializer.pl` |
| `assertz` | 20 | `python/helper.pl`, `src/filereader.pl`, `src/main.pl`, `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `atom` | 25 | `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `src/specializer.pl`, `src/translator.pl` |
| `atom_chars` | 3 | `src/metta.pl`, `src/parser.pl`, `src/metta.pl:register_fun` |
| `atom_codes` | 3 | `src/parser.pl` |
| `atom_concat` | 3 | `src/metta.pl`, `src/metta.pl:register_fun` |
| `atom_number` | 1 | `src/metta.pl` |
| `atom_string` | 7 | `lib/lib_import.pl`, `src/metta.pl`, `src/parser.pl`, `lib/lib_tabling.metta` |
| `atomic` | 5 | `src/translator.pl` |
| `atomic_list_concat` | 8 | `lib/lib_import.pl`, `src/metta.pl` |
| `atomics_to_string` | 1 | `lib/lib_tabling.metta` |
| `asin` | 1 | `src/metta.pl` |
| `atan` | 1 | `src/metta.pl` |
| `autoload` | 1 | `src/metta.pl` |
| `blanks` | 15 | `src/filereader.pl`, `src/parser.pl` |
| `blanks_to_nl` | 1 | `src/filereader.pl` |
| `bagof` | 1 | `src/specializer.pl` |
| `call` | 13 | `python/helper.pl`, `src/metta.pl`, `src/specializer.pl`, `src/translator.pl` |
| `catch` | 16 | `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl`, `lib/lib_spaces.metta` |
| `ceil` | 1 | `src/metta.pl` |
| `clause` | 4 | `src/filereader.pl`, `src/spaces.pl`, `src/specializer.pl` |
| `close` | 6 | `lib/lib_import.pl` |
| `compound_name_arguments` | 3 | `src/metta.pl` |
| `concurrent_and` | 2 | `src/translator.pl` |
| `consult` | 6 | `lib/lib_import.pl`, `lib/lib_zar.metta`, `python/petta.py` |
| `compound` | 3 | `src/translator.pl` |
| `copy_term` | 6 | `src/metta.pl`, `src/specializer.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `cos` | 2 | `src/metta.pl` |
| `current_op` | 2 | `src/translator.pl` |
| `current_predicate` | 6 | `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `current_prolog_flag` | 5 | `lib/lib_zar.pl`, `src/filereader.pl`, `src/main.pl`, `src/metta.pl` |
| `cyclic_term` | 4 | `src/spaces.pl`, `src/translator.pl` |
| `directory_file_path` | 3 | `lib/lib_import.pl`, `src/metta.pl` |
| `div` | 1 | `src/metta.pl` |
| `empty_assoc` | 1 | `src/metta.pl` |
| `eos` | 1 | `src/filereader.pl` |
| `erase` | 2 | `src/spaces.pl`, `src/specializer.pl` |
| `exclude` | 5 | `src/metta.pl`, `src/translator.pl` |
| `ensure_loaded` | 3 | `src/main.pl`, `src/metta.pl` |
| `exists_directory` | 2 | `lib/lib_import.pl` |
| `exists_file` | 5 | `lib/lib_import.pl`, `src/metta.pl`, `src/metta.pl:register_fun` |
| `file_base_name` | 1 | `src/metta.pl` |
| `file_directory_name` | 3 | `python/helper.pl`, `src/main.pl`, `src/metta.pl` |
| `file_name_extension` | 3 | `src/metta.pl` |
| `findall` | 7 | `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `flatten` | 3 | `src/translator.pl` |
| `floor` | 1 | `src/metta.pl` |
| `foldall` | 1 | `src/translator.pl` |
| `foldl` | 3 | `src/metta.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `forall` | 8 | `src/filereader.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `format` | 28 | `lib/lib_import.pl`, `src/filereader.pl`, `src/main.pl`, `src/metta.pl`, `src/parser.pl`, `src/specializer.pl`, `src/translator.pl` |
| `format_time` | 1 | `src/metta.pl` |
| `functor` | 3 | `src/spaces.pl`, `src/specializer.pl` |
| `get_assoc` | 1 | `src/metta.pl` |
| `get_time` | 2 | `src/metta.pl` |
| `halt` | 3 | `src/main.pl`, `src/metta.pl` |
| `include` | 1 | `src/translator.pl` |
| `initialization` | 1 | `src/main.pl` |
| `intersection` | 2 | `src/metta.pl`, `src/translator.pl` |
| `is` | 40 | `src/filereader.pl`, `src/main.pl`, `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `is_list` | 18 | `src/metta.pl`, `src/parser.pl`, `src/specializer.pl`, `src/translator.pl` |
| `last` | 4 | `lib/lib_import.pl`, `src/metta.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `length` | 12 | `lib/lib_zar.pl`, `src/filereader.pl`, `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `listing` | 2 | `src/main.pl`, `src/metta.pl` |
| `list_to_set` | 3 | `src/metta.pl`, `src/metta.pl:register_fun` |
| `load_files` | 1 | `lib/lib_tabling.metta` |
| `log` | 3 | `src/metta.pl` |
| `make_directory_path` | 1 | `lib/lib_import.pl` |
| `maplist` | 18 | `python/helper.pl`, `src/filereader.pl`, `src/main.pl`, `src/metta.pl`, `src/specializer.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `max_list` | 1 | `src/metta.pl` |
| `member` | 23 | `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl`, `src/metta.pl:register_fun` |
| `memberchk` | 4 | `src/filereader.pl`, `src/parser.pl` |
| `min_list` | 1 | `src/metta.pl` |
| `mod` | 2 | `src/metta.pl` |
| `msort` | 3 | `src/metta.pl`, `src/metta.pl:register_fun` |
| `must_be` | 2 | `src/metta.pl` |
| `nb_delete` | 2 | `src/spaces.pl`, `src/specializer.pl` |
| `nb_getval` | 7 | `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `nb_setval` | 7 | `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `nonvar` | 9 | `src/metta.pl`, `src/specializer.pl`, `src/translator.pl` |
| `nth0` | 3 | `lib/lib_zar.pl`, `src/metta.pl` |
| `number` | 6 | `src/metta.pl`, `src/parser.pl`, `src/translator.pl` |
| `number_codes` | 1 | `src/parser.pl` |
| `numbervars` | 1 | `src/metta.pl` |
| `once` | 3 | `src/spaces.pl`, `src/translator.pl` |
| `open` | 2 | `lib/lib_import.pl` |
| `open_string` | 1 | `lib/lib_tabling.metta` |
| `phrase` | 3 | `src/filereader.pl`, `src/parser.pl` |
| `portray_clause` | 3 | `src/filereader.pl`, `src/translator.pl` |
| `process_create` | 2 | `lib/lib_import.pl` |
| `prolog_load_context` | 1 | `src/metta.pl` |
| `put_assoc` | 1 | `src/metta.pl` |
| `py_call` | 5 | `src/metta.pl` |
| `qcompile` | 2 | `lib/lib_import.pl` |
| `random` | 3 | `src/metta.pl` |
| `random_between` | 2 | `src/metta.pl` |
| `read_file_to_string` | 1 | `src/filereader.pl` |
| `read_line_to_string` | 2 | `lib/lib_import.pl`, `src/metta.pl` |
| `read_string` | 4 | `lib/lib_import.pl` |
| `retract` | 1 | `src/metta.pl` |
| `retractall` | 14 | `python/helper.pl`, `src/metta.pl`, `src/spaces.pl`, `src/specializer.pl` |
| `reverse` | 3 | `src/filereader.pl`, `src/metta.pl`, `src/metta.pl:register_fun` |
| `round` | 1 | `src/metta.pl` |
| `select` | 3 | `src/metta.pl`, `src/spaces.pl`, `src/translator.pl` |
| `setup_call_cleanup` | 3 | `lib/lib_import.pl`, `src/specializer.pl` |
| `set_prolog_flag` | 1 | `python/petta.py` |
| `sin` | 2 | `src/metta.pl` |
| `sort` | 2 | `src/metta.pl`, `src/metta.pl:register_fun` |
| `split_string` | 2 | `lib/lib_import.pl` |
| `sqrt` | 2 | `src/metta.pl` |
| `string_codes` | 8 | `src/filereader.pl`, `src/parser.pl` |
| `string` | 4 | `src/metta.pl`, `src/parser.pl` |
| `string_without` | 3 | `src/filereader.pl`, `src/parser.pl` |
| `style_check` | 1 | `lib/lib_import.pl` |
| `sub_atom` | 2 | `src/metta.pl` |
| `sub_string` | 3 | `lib/lib_import.pl` |
| `subsumes_term` | 1 | `src/translator.pl` |
| `tan` | 1 | `src/metta.pl` |
| `term_hash` | 3 | `src/metta.pl`, `src/metta.pl:register_fun` |
| `term_variables` | 3 | `src/specializer.pl`, `src/translator.pl` |
| `term_to_atom` | 2 | `src/metta.pl`, `src/parser.pl` |
| `throw` | 4 | `src/filereader.pl`, `src/parser.pl` |
| `transaction` | 2 | `src/translator.pl` |
| `truncate` | 1 | `src/metta.pl` |
| `use_module` | 18 | `lib/lib_import.pl`, `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `lib/lib_zar.metta` |
| `var` | 12 | `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `with_mutex` | 2 | `src/translator.pl` |
| `=..` | 20 | `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `=:=` | 3 | `src/metta.pl` |
| `=@=` | 4 | `src/metta.pl` |
| `==` | 76 | `lib/lib_import.pl`, `src/filereader.pl`, `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/specializer.pl`, `src/translator.pl` |
| `=<` | 3 | `src/metta.pl`, `src/translator.pl` |
| `>=` | 1 | `src/metta.pl` |
| `\+` | 16 | `src/metta.pl`, `src/parser.pl`, `src/spaces.pl`, `src/translator.pl` |

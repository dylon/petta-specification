# Generated Python Wrapper API Inventory

Source: public Python classes/functions under `../PeTTa/python/**/*.py`, `../PeTTa/lib/*.py`, and `../PeTTa/python/helper.pl` wrapper helper predicates.

| API | Arguments | Source |
| --- | --- | --- |
| `openrouter_chat` | `model, prompt, max_tokens, effort` | `lib/lib_llm.py` |
| `openrouter_embed` | `model, text` | `lib/lib_llm.py` |
| `PatternOperation.__init__` | `self, name, op, unwrap, rec` | `python/HE/pettamorph.py` |
| `PatternOperation.execute` | `self` | `python/HE/pettamorph.py` |
| `wrapnpop` | `func` | `python/HE/pettamorph.py` |
| `call_petta` | `` | `python/HE/pettamorph.py` |
| `petta_atoms` | `metta` | `python/HE/pettamorph.py` |
| `PeTTa.__init__` | `self, verbose, petta_path` | `python/petta.py` |
| `PeTTa.load_metta_file` | `self, file_path` | `python/petta.py` |
| `PeTTa.process_metta_string` | `self, metta_code` | `python/petta.py` |
| `maybe_enable_silent/1` | `true ; false` | `python/helper.pl` |
| `set_working_dir/2` | `load_metta_file, File ; _, _` | `python/helper.pl` |
| `run_metta_helper/4` | `Verbose, Predicate, Arg, ResultsR` | `python/helper.pl` |

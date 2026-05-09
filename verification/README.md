# Verification Tools

Scripts:

- `symbol_coverage.py` extracts PeTTa special forms and registered functions
  from `../PeTTa` and checks that `spec/B-symbols.md` mentions them.
- `semantic_coverage.py` checks that every extracted registered symbol and
  translator form appears in a normative semantic table row and can generate
  `spec/generated/semantic-coverage.md`.
- `host_coverage.py` checks that PeTTa-used SWI primitives appear in the
  normative host semantics.
- `effect_coverage.py` generates and checks `spec/generated/effect-coverage.md`.
- `conformance_symbol_coverage.py` checks syntactic head occurrence for every
  source-extracted native symbol and translator form. It is a smoke gate, not
  a proof of behavioral branch coverage.
- `library_conformance_coverage.py` checks that generated library exports have
  executable conformance coverage or source-normative gate classification.
- `forbidden_placeholder_lint.py` rejects placeholder language and unfinished
  Rocq proof markers in tracked specification artifacts.
- `xref_check.py` checks that local spec cross-references point to existing
  files.
- `check_profiles.py` validates profile YAML files.
- `run_petta_conformance.py` runs `.metta` tests against PeTTa.
- `setup_petta_python_env.py` creates `../PeTTa/venv/`, installs dependencies
  declared by `../PeTTa/python`, and verifies both `janus_swi` and the pinned
  PeTTa Python wrapper source.
- `run_json_observations.py` executes JSON observation producer fixtures and
  compares them against paired `.expected.json` observations. Use
  `--require-producers` for implementation verification runs.
- `compare_observations.py` compares two JSON observation files.
- `validate_observation_fixtures.py` validates JSON effect-trace fixtures for
  alternative implementations that can emit the full observation schema.
- `generate_inventory.py` writes source-derived inventories into
  `spec/generated/` and can check whether they are current.

All scripts use only the Python standard library. `setup_petta_python_env.py`
invokes `uv` when available and `pip` inside `../PeTTa/venv/`; pass `--no-uv`
to install dependency ranges directly from `../PeTTa/python/pyproject.toml`.

# PeTTa Conformance Tests

This directory contains PeTTa-specific conformance tests. Tests are ordinary
`.metta` files paired with `.expected.yaml` files.

Run the full suite:

```bash
python3 verification/run_petta_conformance.py \
  --petta ../PeTTa/run.sh \
  --conformance-dir conformance \
  --features prolog-ffi,python-ffi,static-import,git-import
```

Feature-gated tests require their features through the `--features` option.
The suite includes host, effect, transaction, concurrency, Prolog FFI, and
Janus coverage for the local SWI/Python environment.

JSON observation producers, including the Python wrapper API fixture, are run
with:

```bash
python3 verification/run_json_observations.py --conformance-dir conformance --features python-ffi
```

The Python wrapper API fixture requires PeTTa's Python dependencies. Create the
PeTTa-owned environment first:

```bash
python3 verification/setup_petta_python_env.py
"$(cd ../PeTTa && pwd)"/venv/bin/python verification/run_json_observations.py \
  --conformance-dir conformance \
  --features prolog-ffi,python-ffi,static-import,git-import
```

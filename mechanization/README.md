# PeTTa Mechanization

This directory contains the buildable Rocq model for the PeTTa semantic core
interfaces: PeTTa terms, observations, SWI/WAM-style host state, effect traces,
dynamic database operations, transactions, concurrency, Janus conversion,
translation classes, builtin classes, and bisimilarity over rich observations.
It is a checked semantic model for the specification interfaces, not a complete
machine-checked proof of every clause in `../PeTTa/src/*.pl`.

Build:

```bash
make -C mechanization
```

Files:

- `Terms.v` - PeTTa runtime terms, including improper lists, compounds,
  attributed variables, partial closures, and display-variable abstraction.
- `Spaces.v` - list model of dynamic atomspaces and add/match facts.
- `Observations.v` - observation equivalence lemmas.
- `HostTerms.v` - SWI variant relation that preserves variable sharing.
- `WAMState.v`, `PrologGoals.v`, `DynamicDB.v`, `Transactions.v` - host model,
  including explicit transaction, mutex, host-call, collection, and FFI goal
  constructors used by the translation model.
- `Effects.v`, `Concurrency.v`, `JanusModel.v` - effect and foreign models.
- `Translation.v`, `Builtins.v`, `Bisimilarity.v` - PeTTa semantic interfaces.

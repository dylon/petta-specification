From Stdlib Require Import String.
From PeTTaSpec Require Import Effects.

Open Scope string_scope.

Inductive builtin_class : Type :=
| PureBuiltin
| BranchingBuiltin
| DynamicDBBuiltin
| StateBuiltin
| HostCallBuiltin
| JanusBuiltin
| ThreadBuiltin
| TransactionBuiltin.

Definition builtin_effect (c : builtin_class) : option effect_kind :=
  match c with
  | PureBuiltin => None
  | BranchingBuiltin => None
  | DynamicDBBuiltin => Some EffDynamicDB
  | StateBuiltin => Some EffNBStore
  | HostCallBuiltin => Some EffPrologFFI
  | JanusBuiltin => Some EffJanus
  | ThreadBuiltin => Some EffThread
  | TransactionBuiltin => Some EffDynamicDB
  end.

Theorem pure_builtin_has_no_effect :
  builtin_effect PureBuiltin = None.
Proof.
  reflexivity.
Qed.

Theorem janus_builtin_has_janus_effect :
  builtin_effect JanusBuiltin = Some EffJanus.
Proof.
  reflexivity.
Qed.

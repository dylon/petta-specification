From Stdlib Require Import List String.

Import ListNotations.
Open Scope string_scope.

Inductive effect_kind : Type :=
| EffStdout
| EffStderr
| EffStdin
| EffHalt
| EffDynamicDB
| EffNBStore
| EffFilesystem
| EffProcess
| EffRandom
| EffTime
| EffPrologFFI
| EffJanus
| EffThread.

Record effect : Type := mkEffect
  { eff_kind : effect_kind
  ; eff_target : string
  ; eff_payload : string
  }.

Definition trace := list effect.

Definition emit (e : effect) (tr : trace) : trace :=
  (tr ++ [e])%list.

Theorem emit_preserves_prefix : forall tr e, exists tail, emit e tr = (tr ++ tail)%list.
Proof.
  intros tr e. exists [e]. reflexivity.
Qed.

Theorem emit_nonempty : forall tr e, emit e tr <> [].
Proof.
  intros tr e H. unfold emit in H.
  destruct tr; discriminate.
Qed.

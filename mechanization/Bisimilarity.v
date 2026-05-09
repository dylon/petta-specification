From Stdlib Require Import List.
From PeTTaSpec Require Import Observations Effects.

Import ListNotations.

Record rich_observation : Type := mkRichObservation
  { robs_base : observation
  ; robs_effects : trace
  }.

Definition rich_observation_equiv (a b : rich_observation) : Prop :=
  observation_equiv (robs_base a) (robs_base b) /\
  robs_effects a = robs_effects b.

Theorem rich_observation_equiv_refl :
  forall o, rich_observation_equiv o o.
Proof.
  intro o. split.
  - apply observation_equiv_refl.
  - reflexivity.
Qed.

Theorem rich_observation_equiv_sym :
  forall a b, rich_observation_equiv a b -> rich_observation_equiv b a.
Proof.
  intros a b [Hobs Heff]. split.
  - apply observation_equiv_sym. exact Hobs.
  - symmetry. exact Heff.
Qed.

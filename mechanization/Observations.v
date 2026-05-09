From Stdlib Require Import List String Sorting.Permutation.
From PeTTaSpec Require Import Terms Effects.

Import ListNotations.

Record observation : Type := mkObservation
  { obs_results : list term
  ; obs_exit_code : nat
  ; obs_stdout : list string
  ; obs_stderr : list string
  ; obs_exceptions : list term
  ; obs_side_effects : trace
  }.

Definition result_equiv (xs ys : list term) : Prop :=
  Forall2 alpha_equiv xs ys.

Inductive ordered_or_multiset {A : Type} : bool -> list A -> list A -> Prop :=
| OrderedCompare : forall xs,
    ordered_or_multiset true xs xs
| MultisetCompare : forall xs ys,
    Permutation xs ys ->
    ordered_or_multiset false xs ys.

Record observation_compare_mode : Type := mkObservationCompareMode
  { mode_result_order : bool
  ; mode_effect_order : bool
  }.

Definition observation_equiv (a b : observation) : Prop :=
  result_equiv (obs_results a) (obs_results b) /\
  obs_exit_code a = obs_exit_code b /\
  obs_stdout a = obs_stdout b /\
  obs_stderr a = obs_stderr b /\
  result_equiv (obs_exceptions a) (obs_exceptions b) /\
  obs_side_effects a = obs_side_effects b.

Definition observation_equiv_mode (mode : observation_compare_mode) (a b : observation) : Prop :=
  ordered_or_multiset (mode_result_order mode) (obs_results a) (obs_results b) /\
  obs_exit_code a = obs_exit_code b /\
  obs_stdout a = obs_stdout b /\
  obs_stderr a = obs_stderr b /\
  result_equiv (obs_exceptions a) (obs_exceptions b) /\
  ordered_or_multiset (mode_effect_order mode) (obs_side_effects a) (obs_side_effects b).

Theorem result_equiv_refl : forall xs, result_equiv xs xs.
Proof.
  induction xs as [| x xs IH].
  - constructor.
  - constructor.
    + apply alpha_equiv_refl.
    + exact IH.
Qed.

Theorem result_equiv_sym :
  forall xs ys, result_equiv xs ys -> result_equiv ys xs.
Proof.
  intros xs ys H. induction H.
  - constructor.
  - constructor.
    + apply alpha_equiv_sym. exact H.
    + exact IHForall2.
Qed.

Theorem result_equiv_trans :
  forall xs ys zs,
    result_equiv xs ys ->
    result_equiv ys zs ->
    result_equiv xs zs.
Proof.
  intros xs ys zs Hxy. revert zs.
  induction Hxy; intros zs Hyz.
  - inversion Hyz. constructor.
  - inversion Hyz; subst.
    constructor.
    + eapply alpha_equiv_trans; eauto.
    + apply IHHxy. exact H4.
Qed.

Theorem observation_equiv_refl : forall o, observation_equiv o o.
Proof.
  destruct o as [rs code out err exceptions effects].
  unfold observation_equiv. simpl.
  repeat split; try reflexivity; apply result_equiv_refl.
Qed.

Theorem observation_equiv_sym :
  forall a b, observation_equiv a b -> observation_equiv b a.
Proof.
  intros a b [Hrs [Hcode [Hout [Herr [Hexn Heff]]]]].
  unfold observation_equiv in *. simpl in *.
  repeat split.
  - apply result_equiv_sym. exact Hrs.
  - symmetry. exact Hcode.
  - symmetry. exact Hout.
  - symmetry. exact Herr.
  - apply result_equiv_sym. exact Hexn.
  - symmetry. exact Heff.
Qed.

Theorem observation_equiv_trans :
  forall a b c,
    observation_equiv a b ->
    observation_equiv b c ->
    observation_equiv a c.
Proof.
  intros a b c [Hab_rs [Hab_code [Hab_out [Hab_err [Hab_exn Hab_eff]]]]]
               [Hbc_rs [Hbc_code [Hbc_out [Hbc_err [Hbc_exn Hbc_eff]]]]].
  unfold observation_equiv in *. simpl in *.
  repeat split.
  - eapply result_equiv_trans; eauto.
  - transitivity (obs_exit_code b); assumption.
  - transitivity (obs_stdout b); assumption.
  - transitivity (obs_stderr b); assumption.
  - eapply result_equiv_trans; eauto.
  - transitivity (obs_side_effects b); assumption.
Qed.

Theorem observation_equiv_mode_ordered_refl :
  forall o,
    observation_equiv_mode (mkObservationCompareMode true true) o o.
Proof.
  intro o. destruct o as [rs code out err exceptions effects].
  unfold observation_equiv_mode. simpl.
  repeat split; try reflexivity; try constructor.
  apply result_equiv_refl.
Qed.

Theorem observation_equiv_mode_multiset_refl :
  forall o,
    observation_equiv_mode (mkObservationCompareMode false false) o o.
Proof.
  intro o. destruct o as [rs code out err exceptions effects].
  unfold observation_equiv_mode. simpl.
  repeat split; try reflexivity.
  - constructor. apply Permutation_refl.
  - apply result_equiv_refl.
  - constructor. apply Permutation_refl.
Qed.

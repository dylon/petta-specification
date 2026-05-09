From Stdlib Require Import List Sorting.Permutation String.
From PeTTaSpec Require Import Terms WAMState Effects.

Import ListNotations.
Open Scope string_scope.

Definition answer_multiset_equiv (xs ys : list term) : Prop :=
  Permutation xs ys.

Inductive hyperpose_observation : list term -> list term -> Prop :=
| HyperposeObserved : forall logical observed,
    answer_multiset_equiv logical observed ->
    hyperpose_observation logical observed.

Theorem hyperpose_order_irrelevant :
  forall xs ys,
    Permutation xs ys ->
    hyperpose_observation xs ys.
Proof.
  intros xs ys H. constructor. exact H.
Qed.

Theorem hyperpose_refl : forall xs, hyperpose_observation xs xs.
Proof.
  intro xs. constructor. apply Permutation_refl.
Qed.

Record worker_commit : Type := mkWorkerCommit
  { wc_db_delta : dynamic_db
  ; wc_trace_delta : trace
  }.

Definition externally_visible_after_parent_rollback
  (outer parent_inner : host_state) (workers : list worker_commit) : dynamic_db :=
  (hs_db (rollback_transaction outer parent_inner)
  ++ List.concat (map wc_db_delta workers))%list.

Definition worker_add_effect (name : string) : worker_commit :=
  mkWorkerCommit [mkClause name [] "worker"] [mkEffect EffDynamicDB name "worker-assert"].

Theorem parent_rollback_does_not_delete_worker_commits :
  forall outer parent_inner name,
    In (mkClause name [] "worker")
      (externally_visible_after_parent_rollback outer parent_inner [worker_add_effect name]).
Proof.
  intros outer parent_inner name.
  unfold externally_visible_after_parent_rollback, worker_add_effect.
  simpl. apply in_or_app. right. simpl. left. reflexivity.
Qed.

Theorem parent_rollback_still_restores_parent_db_component :
  forall outer parent_inner (workers : list worker_commit),
    hs_db (rollback_transaction outer parent_inner) = hs_db outer.
Proof.
  intros outer parent_inner workers. reflexivity.
Qed.

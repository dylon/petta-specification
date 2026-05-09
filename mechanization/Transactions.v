From Stdlib Require Import List String.
From PeTTaSpec Require Import WAMState PrologGoals.

Import ListNotations.
Open Scope string_scope.

Inductive transaction_exec : host_state -> goal -> outcome -> Prop :=
| TransactionCommit : forall outer inner g,
    exec outer g (OSuccess inner) ->
    transaction_exec outer g (OSuccess (commit_transaction outer inner))
| TransactionRollbackFailure : forall outer inner g,
    exec outer g (OFailure inner) ->
    transaction_exec outer g (OFailure (rollback_transaction outer inner))
| TransactionRollbackException : forall outer inner g e,
    exec outer g (OException e inner) ->
    transaction_exec outer g (OException e (rollback_transaction outer inner)).

Theorem rollback_restores_db : forall outer inner,
  hs_db (rollback_transaction outer inner) = hs_db outer.
Proof.
  reflexivity.
Qed.

Theorem commit_uses_inner_db : forall outer inner,
  hs_db (commit_transaction outer inner) = hs_db inner.
Proof.
  reflexivity.
Qed.

Theorem rollback_preserves_non_db_effects : forall outer inner,
  hs_trace (rollback_transaction outer inner) = hs_trace inner /\
  hs_nb (rollback_transaction outer inner) = hs_nb inner.
Proof.
  intros outer inner. split; reflexivity.
Qed.

Theorem transaction_goal_rolls_back_failure : forall outer inner g,
  exec outer g (OFailure inner) ->
  exec outer (GTransaction g) (OFailure (rollback_transaction outer inner)).
Proof.
  intros outer inner g H. constructor. exact H.
Qed.

Theorem transaction_goal_rolls_back_exception : forall outer inner e g,
  exec outer g (OException e inner) ->
  exec outer (GTransaction g) (OException e (rollback_transaction outer inner)).
Proof.
  intros outer inner e g H. constructor. exact H.
Qed.

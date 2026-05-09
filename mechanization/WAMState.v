From Stdlib Require Import List String.
From PeTTaSpec Require Import Terms Effects.

Import ListNotations.
Open Scope string_scope.

Record clause : Type := mkClause
  { clause_head : string
  ; clause_args : list term
  ; clause_body_id : string
  }.

Definition dynamic_db := list clause.
Definition nb_store := list (string * term).

Record host_state : Type := mkHostState
  { hs_heap : list term
  ; hs_choices : list nat
  ; hs_cut_barrier : nat
  ; hs_db : dynamic_db
  ; hs_nb : nb_store
  ; hs_trace : trace
  }.

Definition empty_host_state : host_state :=
  mkHostState [] [] 0 [] [] [].

Definition with_db (s : host_state) (db : dynamic_db) : host_state :=
  mkHostState (hs_heap s) (hs_choices s) (hs_cut_barrier s) db (hs_nb s) (hs_trace s).

Definition with_trace (s : host_state) (tr : trace) : host_state :=
  mkHostState (hs_heap s) (hs_choices s) (hs_cut_barrier s) (hs_db s) (hs_nb s) tr.

Definition with_choices (s : host_state) (choices : list nat) : host_state :=
  mkHostState (hs_heap s) choices (hs_cut_barrier s) (hs_db s) (hs_nb s) (hs_trace s).

Definition commit_transaction (outer inner : host_state) : host_state :=
  mkHostState (hs_heap inner) (hs_choices outer) (hs_cut_barrier outer)
    (hs_db inner) (hs_nb inner) (hs_trace inner).

Definition rollback_transaction (outer inner : host_state) : host_state :=
  mkHostState (hs_heap inner) (hs_choices outer) (hs_cut_barrier outer)
    (hs_db outer) (hs_nb inner) (hs_trace inner).

Theorem with_db_sets_db : forall s db, hs_db (with_db s db) = db.
Proof.
  reflexivity.
Qed.

Theorem with_trace_sets_trace : forall s tr, hs_trace (with_trace s tr) = tr.
Proof.
  reflexivity.
Qed.

Theorem with_choices_sets_choices : forall s choices, hs_choices (with_choices s choices) = choices.
Proof.
  reflexivity.
Qed.

Theorem rollback_transaction_restores_db : forall outer inner,
  hs_db (rollback_transaction outer inner) = hs_db outer.
Proof.
  reflexivity.
Qed.

Theorem rollback_transaction_preserves_inner_nb : forall outer inner,
  hs_nb (rollback_transaction outer inner) = hs_nb inner.
Proof.
  reflexivity.
Qed.

Theorem rollback_transaction_preserves_inner_trace : forall outer inner,
  hs_trace (rollback_transaction outer inner) = hs_trace inner.
Proof.
  reflexivity.
Qed.

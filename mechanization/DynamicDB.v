From Stdlib Require Import List String.
From PeTTaSpec Require Import WAMState Effects.

Import ListNotations.
Open Scope string_scope.

Definition asserta_clause (c : clause) (db : dynamic_db) : dynamic_db :=
  c :: db.

Definition assertz_clause (c : clause) (db : dynamic_db) : dynamic_db :=
  (db ++ [c])%list.

Definition same_head (name : string) (c : clause) : bool :=
  if String.eqb name (clause_head c) then true else false.

Definition retractall_head (name : string) (db : dynamic_db) : dynamic_db :=
  filter (fun c => negb (same_head name c)) db.

Definition assertz_effect (c : clause) : effect :=
  mkEffect EffDynamicDB (clause_head c) "assertz".

Theorem assertz_clause_contains : forall c db, In c (assertz_clause c db).
Proof.
  intros c db. unfold assertz_clause. apply in_or_app. right. simpl. left. reflexivity.
Qed.

Theorem asserta_clause_first : forall c db, asserta_clause c db = c :: db.
Proof.
  reflexivity.
Qed.

Theorem retractall_head_removes_named :
  forall name db c,
    In c (retractall_head name db) ->
    same_head name c = false.
Proof.
  intros name db c H.
  unfold retractall_head in H.
  apply filter_In in H.
  destruct H as [_ Hkeep].
  destruct (same_head name c); simpl in Hkeep; congruence.
Qed.

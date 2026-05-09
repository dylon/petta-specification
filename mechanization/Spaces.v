From Stdlib Require Import List String Arith.PeanoNat.
From PeTTaSpec Require Import Terms.

Import ListNotations.
Open Scope string_scope.

Definition space : Type := list term.

Definition empty_space : space := [].

Definition add_atom (s : space) (t : term) : space :=
  (s ++ [t])%list.

Definition get_atoms (s : space) : list term :=
  s.

Definition substitution : Type := nat -> option term.

Definition empty_subst : substitution := fun _ => None.

Definition bind_subst (x : nat) (value : term) (sigma : substitution) : substitution :=
  fun y => if Nat.eqb x y then Some value else sigma y.

Inductive unify_match : term -> term -> substitution -> Prop :=
| UnifySame : forall t,
    unify_match t t empty_subst
| UnifyVar : forall x value,
    unify_match (TVar x) value (bind_subst x value empty_subst)
| UnifyExprNil :
    unify_match (TExpr []) (TExpr []) empty_subst
| UnifyExprCons : forall ph pt vh vt sigma_head sigma_tail,
    unify_match ph vh sigma_head ->
    unify_match (TExpr pt) (TExpr vt) sigma_tail ->
    unify_match (TExpr (ph :: pt)) (TExpr (vh :: vt)) sigma_tail
| UnifyBinarySymbolVar : forall sym x value,
    unify_match (TExpr [TSymbol sym; TVar x]) (TExpr [TSymbol sym; value])
      (bind_subst x value empty_subst).

Inductive member_match (pattern : term) (s : space) (observed : term) (sigma : substitution) : Prop :=
| MemberMatch :
    In observed s ->
    unify_match pattern observed sigma ->
    member_match pattern s observed sigma.

Theorem add_atom_member :
  forall s t, In t (add_atom s t).
Proof.
  intros s t. unfold add_atom. apply in_or_app. right. simpl. left. reflexivity.
Qed.

Theorem add_atom_matches_self :
  forall s t, member_match t (add_atom s t) t empty_subst.
Proof.
  intros s t. constructor.
  - apply add_atom_member.
  - constructor.
Qed.

Theorem member_match_preserved_by_add :
  forall p s t observed sigma,
    member_match p s observed sigma ->
    member_match p (add_atom s t) observed sigma.
Proof.
  intros p s t observed sigma H.
  inversion H as [Hin Hunify].
  constructor.
  - unfold add_atom. apply in_or_app. left. exact Hin.
  - exact Hunify.
Qed.

Theorem match_binds_variable :
  forall s x value,
    member_match (TExpr [TSymbol "p"; TVar x]) (add_atom s (TExpr [TSymbol "p"; value]))
      (TExpr [TSymbol "p"; value])
      (bind_subst x value empty_subst).
Proof.
  intros s x value. constructor.
  - apply add_atom_member.
  - constructor.
Qed.

Theorem get_atoms_after_add :
  forall s t, get_atoms (add_atom s t) = (get_atoms s ++ [t])%list.
Proof.
  reflexivity.
Qed.

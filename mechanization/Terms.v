From Stdlib Require Import List String ZArith.

Import ListNotations.
Open Scope string_scope.

Inductive host_number : Type :=
| HInteger : Z -> host_number
| HFloat : string -> host_number.

Inductive term : Type :=
| TVar : nat -> term
| TNum : host_number -> term
| TString : string -> term
| TSymbol : string -> term
| TExpr : list term -> term
| TImproperList : term -> term -> term
| TCompound : string -> list term -> term
| TPartial : string -> list term -> term
| TAttributedVar : nat -> string -> term.

Fixpoint map_vars (rho : nat -> nat) (t : term) : term :=
  match t with
  | TVar x => TVar (rho x)
  | TNum n => TNum n
  | TString s => TString s
  | TSymbol s => TSymbol s
  | TExpr xs => TExpr (map (map_vars rho) xs)
  | TImproperList h t => TImproperList (map_vars rho h) (map_vars rho t)
  | TCompound f xs => TCompound f (map (map_vars rho) xs)
  | TPartial f xs => TPartial f (map (map_vars rho) xs)
  | TAttributedVar x a => TAttributedVar (rho x) a
  end.

Lemma map_vars_compose :
  forall rho sigma t,
    map_vars rho (map_vars sigma t) =
    map_vars (fun x => rho (sigma x)) t.
Proof.
  intros rho sigma.
  fix IH 1.
  intro t; destruct t as [x | n | s | s | xs | h tl | f xs | f xs | x a]; simpl; try reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
  - rewrite IH. rewrite IH. reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
Qed.

Lemma map_vars_id :
  forall t,
    map_vars (fun x => x) t = t.
Proof.
  fix IH 1.
  intro t; destruct t as [x | n | s | s | xs | h tl | f xs | f xs | x a]; simpl; try reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
  - rewrite IH. rewrite IH. reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
  - f_equal.
    induction xs as [| x xs IHxs]; simpl.
    + reflexivity.
    + rewrite IH. rewrite IHxs. reflexivity.
Qed.

Definition alpha_equiv (a b : term) : Prop :=
  exists forward backward,
    map_vars forward a = b /\
    map_vars backward b = a.

Theorem alpha_equiv_refl : forall t, alpha_equiv t t.
Proof.
  intro t. exists (fun x => x), (fun x => x). split; apply map_vars_id.
Qed.

Theorem alpha_equiv_sym : forall a b, alpha_equiv a b -> alpha_equiv b a.
Proof.
  intros a b [forward [backward [Hab Hba]]].
  exists backward, forward. split; assumption.
Qed.

Theorem alpha_equiv_trans :
  forall a b c, alpha_equiv a b -> alpha_equiv b c -> alpha_equiv a c.
Proof.
  intros a b c [fab [gba [Hab Hba]]] [fbc [gcb [Hbc Hcb]]].
  exists (fun x => fbc (fab x)), (fun x => gba (gcb x)).
  split.
  - rewrite <- map_vars_compose. rewrite Hab. exact Hbc.
  - rewrite <- map_vars_compose. rewrite Hcb. exact Hba.
Qed.

Example alpha_equiv_renames_variables :
  alpha_equiv (TExpr [TVar 10; TVar 10]) (TExpr [TVar 3; TVar 3]).
Proof.
  exists (fun _ => 3), (fun _ => 10). split; reflexivity.
Qed.

Example alpha_equiv_preserves_sharing :
  ~ alpha_equiv (TExpr [TVar 10; TVar 10]) (TExpr [TVar 3; TVar 4]).
Proof.
  intros [forward [backward [H _]]]. simpl in H.
  inversion H; subst.
  inversion H2; subst.
  congruence.
Qed.

Example alpha_equiv_preserves_symbols :
  ~ alpha_equiv (TExpr [TSymbol "x"]) (TExpr [TSymbol "y"]).
Proof.
  intros [forward [backward [H _]]]. simpl in H. discriminate.
Qed.

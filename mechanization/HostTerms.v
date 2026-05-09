From Stdlib Require Import List Arith.
From PeTTaSpec Require Import Terms.

Import ListNotations.

Definition var_pair := (nat * nat)%type.
Definition var_env := list var_pair.

Fixpoint left_seen (x : nat) (env : var_env) : bool :=
  match env with
  | [] => false
  | (a, _) :: rest => if Nat.eqb x a then true else left_seen x rest
  end.

Fixpoint right_seen (y : nat) (env : var_env) : bool :=
  match env with
  | [] => false
  | (_, b) :: rest => if Nat.eqb y b then true else right_seen y rest
  end.

Inductive bind_pair : var_env -> nat -> nat -> var_env -> Prop :=
| BindSeen : forall env x y,
    In (x, y) env ->
    bind_pair env x y env
| BindFresh : forall env x y,
    left_seen x env = false ->
    right_seen y env = false ->
    bind_pair env x y ((x, y) :: env).

Inductive variant_term : var_env -> term -> term -> var_env -> Prop :=
| VariantVar : forall env env' x y,
    bind_pair env x y env' ->
    variant_term env (TVar x) (TVar y) env'
| VariantNum : forall env n,
    variant_term env (TNum n) (TNum n) env
| VariantString : forall env s,
    variant_term env (TString s) (TString s) env
| VariantSymbol : forall env s,
    variant_term env (TSymbol s) (TSymbol s) env
| VariantExpr : forall env env' xs ys,
    variant_terms env xs ys env' ->
    variant_term env (TExpr xs) (TExpr ys) env'
| VariantImproperList : forall env env1 env2 hx hy tx ty,
    variant_term env hx hy env1 ->
    variant_term env1 tx ty env2 ->
    variant_term env (TImproperList hx tx) (TImproperList hy ty) env2
| VariantCompound : forall env env' f xs ys,
    variant_terms env xs ys env' ->
    variant_term env (TCompound f xs) (TCompound f ys) env'
| VariantPartial : forall env env' f xs ys,
    variant_terms env xs ys env' ->
    variant_term env (TPartial f xs) (TPartial f ys) env'
| VariantAttributedVar : forall env env' x y attrs,
    bind_pair env x y env' ->
    variant_term env (TAttributedVar x attrs) (TAttributedVar y attrs) env'
with variant_terms : var_env -> list term -> list term -> var_env -> Prop :=
| VariantNil : forall env,
    variant_terms env [] [] env
| VariantCons : forall env env1 env2 x y xs ys,
    variant_term env x y env1 ->
    variant_terms env1 xs ys env2 ->
    variant_terms env (x :: xs) (y :: ys) env2.

Definition swi_variant (a b : term) : Prop :=
  exists env, variant_term [] a b env.

Example variant_same_sharing :
  swi_variant (TExpr [TVar 1; TVar 1]) (TExpr [TVar 7; TVar 7]).
Proof.
  unfold swi_variant.
  eexists.
  apply VariantExpr.
  eapply VariantCons.
  - apply VariantVar. apply BindFresh; reflexivity.
  - eapply VariantCons.
    + apply VariantVar. apply BindSeen. simpl. left. reflexivity.
    + apply VariantNil.
Qed.

From Stdlib Require Import List String.
From PeTTaSpec Require Import Terms PrologGoals WAMState Effects.

Import ListNotations.
Open Scope string_scope.

Inductive translation_error : Type :=
| ErrLetStarEmpty
| ErrSuperposeEmpty.

Inductive translation_rule : term -> goal -> Prop :=
| TranslateVar : forall x,
    translation_rule (TVar x) GTrue
| TranslateNum : forall n,
    translation_rule (TNum n) GTrue
| TranslateString : forall s,
    translation_rule (TString s) GTrue
| TranslateSymbol : forall s,
    translation_rule (TSymbol s) GTrue
| TranslateImproperList : forall h t,
    translation_rule (TImproperList h t) GTrue
| TranslateCompound : forall f args,
    translation_rule (TCompound f args) GTrue
| TranslatePartial : forall f args,
    translation_rule (TPartial f args) GTrue
| TranslateAttributedVar : forall x attrs,
    translation_rule (TAttributedVar x attrs) GTrue
| TranslateCut :
    translation_rule (TExpr [TSymbol "cut"]) GCut
| TranslateThrow : forall e,
    translation_rule (TExpr [TSymbol "throw"; e]) (GThrow e)
| TranslatePeTTaCatch : forall body g,
    translation_rule body g ->
    translation_rule (TExpr [TSymbol "catch"; body]) (GPeTTaCatch g)
| TranslateProgn : forall a b ga gb,
    translation_rule a ga ->
    translation_rule b gb ->
    translation_rule (TExpr [TSymbol "progn"; a; b]) (GConj ga gb)
| TranslateLet : forall var value body gv gb,
    translation_rule value gv ->
    translation_rule body gb ->
    translation_rule (TExpr [TSymbol "let"; var; value; body]) (GConj gv gb)
| TranslateIf : forall cond then_ else_ gc gt ge,
    translation_rule cond gc ->
    translation_rule then_ gt ->
    translation_rule else_ ge ->
    translation_rule (TExpr [TSymbol "if"; cond; then_; else_])
      (GDisj (GConj gc gt) ge)
| TranslateCase : forall key branches gk,
    translation_rule key gk ->
    translation_rule (TExpr [TSymbol "case"; key; branches]) gk
| TranslateCollapse : forall body g,
    translation_rule body g ->
    translation_rule (TExpr [TSymbol "collapse"; body]) (GFindall body g)
| TranslateSuperposeCons : forall a b ga gb,
    translation_rule a ga ->
    translation_rule (TExpr [TSymbol "superpose"; TExpr b]) gb ->
    translation_rule (TExpr [TSymbol "superpose"; TExpr (a :: b)]) (GDisj ga gb)
| TranslateHyperpose : forall branches,
    translation_rule (TExpr [TSymbol "hyperpose"; TExpr branches])
      (GConcurrentAnd (map (fun branch => GHostCall branch) branches))
| TranslateTransaction : forall body g,
    translation_rule body g ->
    translation_rule (TExpr [TSymbol "transaction"; body]) (GTransaction g)
| TranslateWithMutex : forall mutex body g,
    translation_rule body g ->
    translation_rule (TExpr [TSymbol "with_mutex"; mutex; body])
      (GWithMutex mutex g)
| TranslateCall : forall target,
    translation_rule (TExpr [TSymbol "call"; target]) (GHostCall target)
| TranslateReduce : forall target,
    translation_rule (TExpr [TSymbol "reduce"; target]) (GHostCall target)
| TranslatePredicateForm : forall target,
    translation_rule (TExpr [TSymbol "translatePredicate"; target])
      (GTranslatePredicate target)
| TranslateCallPredicateForm : forall target,
    translation_rule (TExpr [TSymbol "callPredicate"; target])
      (GCallPredicate target)
| TranslateMatch : forall space pattern out,
    translation_rule (TExpr [TSymbol "match"; space; pattern; out])
      (GMatch space pattern out)
| TranslateAssertz : forall name args body,
    translation_rule
      (TExpr [TSymbol "assertz-clause"; TString name; TExpr args; TString body])
      (GAssertz (mkClause name args body))
| TranslatePrint : forall payload,
    translation_rule
      (TExpr [TSymbol "println!"; TString payload])
      (GEmit (mkEffect EffStdout "println!" payload)).

Theorem cut_translates_to_cut :
  translation_rule (TExpr [TSymbol "cut"]) GCut.
Proof.
  constructor.
Qed.

Theorem print_has_stdout_effect :
  forall payload,
    translation_rule
      (TExpr [TSymbol "println!"; TString payload])
      (GEmit (mkEffect EffStdout "println!" payload)).
Proof.
  constructor.
Qed.

Theorem transaction_translation_wraps_goal :
  forall body g,
    translation_rule body g ->
    translation_rule (TExpr [TSymbol "transaction"; body]) (GTransaction g).
Proof.
  intros body g H. constructor. exact H.
Qed.

Theorem hyperpose_translation_creates_concurrent_goal :
  forall branches,
    translation_rule (TExpr [TSymbol "hyperpose"; TExpr branches])
      (GConcurrentAnd (map (fun branch => GHostCall branch) branches)).
Proof.
  constructor.
Qed.

Theorem translate_predicate_translation_is_ffi :
  forall target,
    translation_rule (TExpr [TSymbol "translatePredicate"; target])
      (GTranslatePredicate target).
Proof.
  constructor.
Qed.

Theorem no_translation_letstar_nil :
  forall body g,
    ~ translation_rule (TExpr [TSymbol "let*"; TExpr []; body]) g.
Proof.
  intros body g H. inversion H.
Qed.

Theorem no_translation_superpose_nil :
  forall g,
    ~ translation_rule (TExpr [TSymbol "superpose"; TExpr []]) g.
Proof.
  intros g H. inversion H.
Qed.

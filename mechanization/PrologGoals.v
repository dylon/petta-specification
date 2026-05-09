From Stdlib Require Import List String.
From PeTTaSpec Require Import Terms WAMState Effects DynamicDB.

Import ListNotations.
Open Scope string_scope.

Inductive goal : Type :=
| GTrue
| GFail
| GUnify : term -> term -> goal
| GConj : goal -> goal -> goal
| GDisj : goal -> goal -> goal
| GOnce : goal -> goal
| GCut
| GThrow : term -> goal
| GCatch : goal -> term -> goal -> goal
| GPeTTaCatch : goal -> goal
| GAssertz : clause -> goal
| GFindall : term -> goal -> goal
| GTransaction : goal -> goal
| GWithMutex : term -> goal -> goal
| GConcurrentAnd : list goal -> goal
| GHostCall : term -> goal
| GTranslatePredicate : term -> goal
| GCallPredicate : term -> goal
| GMatch : term -> term -> term -> goal
| GEmit : effect -> goal.

Inductive outcome : Type :=
| OSuccess : host_state -> outcome
| OFailure : host_state -> outcome
| OException : term -> host_state -> outcome.

Definition ffi_trace_state (s : host_state) (label payload : string) : host_state :=
  with_trace s (emit (mkEffect EffPrologFFI label payload) (hs_trace s)).

Inductive host_call_result : string -> term -> host_state -> outcome -> Prop :=
| HostCallSuccess : forall label term s s1,
    host_call_result label term s (OSuccess (ffi_trace_state s1 label "host-call"))
| HostCallFailure : forall label term s s1,
    host_call_result label term s (OFailure (ffi_trace_state s1 label "host-call-failure"))
| HostCallException : forall label term exn s s1,
    host_call_result label term s (OException exn (ffi_trace_state s1 label "host-call-exception")).

Inductive mutex_id : term -> string -> Prop :=
| MutexAtom : forall name,
    mutex_id (TSymbol name) name.

Inductive mutex_error : term -> term -> Prop :=
| MutexInstantiation : forall x,
    mutex_error (TVar x) (TCompound "error" [TSymbol "instantiation_error"])
| MutexType : forall bad,
    (forall name, bad <> TSymbol name) ->
    (forall x, bad <> TVar x) ->
    mutex_error bad (TCompound "error" [TSymbol "type_error"; TSymbol "mutex"; bad]).

Inductive exec : host_state -> goal -> outcome -> Prop :=
| ExecTrue : forall s,
    exec s GTrue (OSuccess s)
| ExecFail : forall s,
    exec s GFail (OFailure s)
| ExecUnifyRefl : forall s t,
    exec s (GUnify t t) (OSuccess s)
| ExecConjSuccess : forall s s1 o g1 g2,
    exec s g1 (OSuccess s1) ->
    exec s1 g2 o ->
    exec s (GConj g1 g2) o
| ExecConjFailure : forall s s1 g1 g2,
    exec s g1 (OFailure s1) ->
    exec s (GConj g1 g2) (OFailure s1)
| ExecConjException : forall s s1 e g1 g2,
    exec s g1 (OException e s1) ->
    exec s (GConj g1 g2) (OException e s1)
| ExecDisjLeft : forall s o g1 g2,
    exec s g1 o ->
    exec s (GDisj g1 g2) o
| ExecDisjRight : forall s o g1 g2,
    exec s g2 o ->
    exec s (GDisj g1 g2) o
| ExecOnce : forall s s1 g,
    exec s g (OSuccess s1) ->
    exec s (GOnce g) (OSuccess s1)
| ExecCut : forall s,
    exec s GCut (OSuccess (with_choices s (firstn (hs_cut_barrier s) (hs_choices s))))
| ExecThrow : forall s e,
    exec s (GThrow e) (OException e s)
| ExecCatchSuccess : forall s s1 g catcher h,
    exec s g (OSuccess s1) ->
    exec s (GCatch g catcher h) (OSuccess s1)
| ExecCatchFailure : forall s s1 g catcher h,
    exec s g (OFailure s1) ->
    exec s (GCatch g catcher h) (OFailure s1)
| ExecCatchException : forall s s1 o e catcher g h,
    exec s g (OException e s1) ->
    alpha_equiv e catcher ->
    exec s1 h o ->
    exec s (GCatch g catcher h) o
| ExecPeTTaCatchSuccess : forall s s1 g,
    exec s g (OSuccess s1) ->
    exec s (GPeTTaCatch g) (OSuccess s1)
| ExecPeTTaCatchFailure : forall s s1 g,
    exec s g (OFailure s1) ->
    exec s (GPeTTaCatch g) (OFailure s1)
| ExecPeTTaCatchException : forall s s1 e g,
    exec s g (OException e s1) ->
    exec s (GPeTTaCatch g) (OSuccess s1)
| ExecAssertz : forall s c,
    exec s (GAssertz c)
      (OSuccess (with_trace (with_db s (assertz_clause c (hs_db s)))
        (emit (assertz_effect c) (hs_trace s))))
| ExecFindallSuccess : forall s s1 template g,
    exec s g (OSuccess s1) ->
    exec s (GFindall template g) (OSuccess s1)
| ExecFindallFailure : forall s s1 template g,
    exec s g (OFailure s1) ->
    exec s (GFindall template g) (OSuccess s1)
| ExecFindallException : forall s s1 e template g,
    exec s g (OException e s1) ->
    exec s (GFindall template g) (OException e s1)
| ExecTransactionCommit : forall outer inner g,
    exec outer g (OSuccess inner) ->
    exec outer (GTransaction g) (OSuccess (commit_transaction outer inner))
| ExecTransactionRollbackFailure : forall outer inner g,
    exec outer g (OFailure inner) ->
    exec outer (GTransaction g) (OFailure (rollback_transaction outer inner))
| ExecTransactionRollbackException : forall outer inner e g,
    exec outer g (OException e inner) ->
    exec outer (GTransaction g) (OException e (rollback_transaction outer inner))
| ExecWithMutexSuccess : forall s s1 mutex name g,
    mutex_id mutex name ->
    exec s (GOnce g) (OSuccess s1) ->
    exec s (GWithMutex mutex g)
      (OSuccess (with_trace s1 (emit (mkEffect EffThread name "with_mutex") (hs_trace s1))))
| ExecWithMutexFailure : forall s s1 mutex name g,
    mutex_id mutex name ->
    exec s (GOnce g) (OFailure s1) ->
    exec s (GWithMutex mutex g)
      (OFailure (with_trace s1 (emit (mkEffect EffThread name "with_mutex") (hs_trace s1))))
| ExecWithMutexException : forall s s1 e mutex name g,
    mutex_id mutex name ->
    exec s (GOnce g) (OException e s1) ->
    exec s (GWithMutex mutex g)
      (OException e (with_trace s1 (emit (mkEffect EffThread name "with_mutex") (hs_trace s1))))
| ExecWithMutexInvalid : forall s mutex exn g,
    mutex_error mutex exn ->
    exec s (GWithMutex mutex g) (OException exn s)
| ExecHostCall : forall s term o,
    host_call_result "call" term s o ->
    exec s (GHostCall term) o
| ExecTranslatePredicate : forall s term o,
    host_call_result "translatePredicate" term s o ->
    exec s (GTranslatePredicate term) o
| ExecCallPredicate : forall s term o,
    host_call_result "callPredicate" term s o ->
    exec s (GCallPredicate term) o
| ExecEmit : forall s e,
    exec s (GEmit e) (OSuccess (with_trace s (emit e (hs_trace s)))).

Theorem true_succeeds : forall s, exec s GTrue (OSuccess s).
Proof.
  constructor.
Qed.

Theorem fail_fails : forall s, exec s GFail (OFailure s).
Proof.
  constructor.
Qed.

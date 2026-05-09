From Stdlib Require Import List String ZArith.
From PeTTaSpec Require Import Terms Effects.

Import ListNotations.
Open Scope string_scope.

Inductive py_value : Type :=
| PyNone
| PyBool : bool -> py_value
| PyInt : Z -> py_value
| PyFloatToken : string -> py_value
| PyString : string -> py_value
| PyList : list py_value -> py_value
| PyObject : string -> py_value.

Inductive janus_convert : term -> py_value -> Prop :=
| ConvertInt : forall n, janus_convert (TNum (HInteger n)) (PyInt n)
| ConvertFloat : forall token, janus_convert (TNum (HFloat token)) (PyFloatToken token)
| ConvertString : forall s, janus_convert (TString s) (PyString s)
| ConvertTrue : janus_convert (TSymbol "true") (PyBool true)
| ConvertFalse : janus_convert (TSymbol "false") (PyBool false)
| ConvertNone : janus_convert (TCompound "@" [TSymbol "none"]) PyNone
| ConvertList : forall ts ps,
    Forall2 janus_convert ts ps ->
    janus_convert (TExpr ts) (PyList ps)
| ConvertObject : forall id,
    janus_convert (TPartial "py-object" [TString id]) (PyObject id).

Definition janus_call_effect (target : string) : effect :=
  mkEffect EffJanus target "py_call".

Theorem list_conversion_length :
  forall ts ps, Forall2 janus_convert ts ps -> List.length ts = List.length ps.
Proof.
  intros ts ps H. induction H; simpl; auto.
Qed.

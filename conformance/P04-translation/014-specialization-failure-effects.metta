(: hofail (-> Expression Expression))
(= (hofail $f) ($f 1))
!(case (collapse (hofail id)) ((($x) hofail-result) (() hofail-empty) (Empty bad)))
!(case (collapse (match &self (: hofail_Spec_[id] $t) $t)) ((($x) specialization-type-leaked) (() no-specialization-type) (Empty bad)))

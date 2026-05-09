!(let $xs (quote ((+ 1 1) (+ 2 2) (+ 3 3))) (hyperpose $xs))
!(let $xs (quote ()) (case (collapse (hyperpose $xs)) ((() dynamic-hyperpose-empty-fails) (Empty bad))))

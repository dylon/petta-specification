(= (inc $x) (+ $x 1))
(= (gt1 $x) (> $x 1))
(= (add2 $acc $x) (+ $acc $x))

!(foldl-atom (1 2 3) 0 add2)
!(map-atom (1 2 3) inc)
!(filter-atom (1 2 3) gt1)

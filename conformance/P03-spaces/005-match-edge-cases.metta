!(match &self (,) comma-ok)
!(progn (add-atom &edge (edge a)) (add-atom &edge (edge2 a)) (match &edge (, (edge $x) (edge2 $x)) $x))
!(progn (add-atom &varpat (vp one)) (collapse (match &varpat $p $p)))

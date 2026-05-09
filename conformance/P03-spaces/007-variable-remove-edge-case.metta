!(case (catch (remove-atom &self $term)) (((Error $e $ctx) remove-var-error) ((Error $e) remove-var-error-1) (Empty remove-var-failed)))

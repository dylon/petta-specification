!(case (catch (add-atom &self $term)) (((Error $e $ctx) add-var-error) ((Error $e) add-var-error-1) (Empty add-var-failed)))

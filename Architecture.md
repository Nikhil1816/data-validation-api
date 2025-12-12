# Architecture Overview

## Schema Validation
The schema contains a `version` and a set of fields.  
Each field specifies a type (`string`, `number`, `boolean`).  
Computed fields are skipped during the initial type validation.

## Computed Fields
Computed fields use `{{placeholder}}` templates.  
They are resolved iteratively using the values already present in 


Conditions are evaluated using a safe expression evaluator that restricts AST node types.  
If a rule with `action: "validate"` evaluates to `False`, an error is reported.

## Determinism & Safety
- Processing order is deterministic.
- Computed-field resolution is idempotent.
- The safe evaluator prevents execution of arbitrary code.
- Depth guard avoids infinite template resolution.

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any, Dict, List
from .engine import validate_types, resolve_computed_fields, execute_rules

app = FastAPI()

class ValidateRequest(BaseModel):
    schema: Dict[str, Any]
    rules: List[Dict[str, Any]]
    data: Dict[str, Any]

@app.post("/validate")
async def validate(req: ValidateRequest):
    schema = req.schema
    rules = req.rules or []
    data = dict(req.data)  
    type_errors = validate_types(schema, data)
    if type_errors:
        return {"errors": type_errors}

    resolved_data, unresolved = resolve_computed_fields(schema, data, max_depth=5)
    if unresolved:
        return {"error": "Max evaluation depth reached"}

    rule_errors = execute_rules(rules, resolved_data)
    if rule_errors:
        return {"errors": rule_errors}

    return {"validatedData": resolved_data}

import ast
import re
from typing import Any, Dict, List, Tuple

TEMPLATE_RE = re.compile(r"{{\s*(?P<key>[a-zA-Z0-9_]+)\s*}}")

ALLOWED_AST_NODES = (
    ast.Expression,
    ast.BoolOp,
    ast.BinOp,
    ast.UnaryOp,
    ast.Compare,
    ast.Name,
    ast.Load,
    ast.Constant,
    ast.Subscript,
    ast.List,
    ast.Tuple,
    ast.Dict,
)

class UnsafeExpression(Exception):
    pass

def _check_ast(node: ast.AST):
    for n in ast.walk(node):
        if not isinstance(n, ALLOWED_AST_NODES):
            raise UnsafeExpression(f"Disallowed expression node: {type(n).__name__}")

def safe_eval_expr(expr: str, names: Dict[str, Any]) -> Any:
    try:
        parsed = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise UnsafeExpression(f"Bad syntax: {e}")
    _check_ast(parsed)
    code = compile(parsed, filename="<expr>", mode="eval")
    return eval(code, {"__builtins__": None}, names)

def resolve_computed_fields(schema: Dict[str, Any], data: Dict[str, Any], max_depth: int = 5) -> Tuple[Dict[str, Any], List[str]]:
    
    fields = schema.get("fields", {})
    computed_fields = {k: v.get("computed") for k, v in fields.items() if v.get("computed")}
    resolved = dict(data) 
    unresolved = set(computed_fields.keys())

    def repl_factory(resolved_map):
        def repl(m):
            k = m.group("key")
            val = resolved_map.get(k)
            return str(val) if val is not None else "{{%s}}" % k
        return repl

    for _depth in range(max_depth):
        progressed = False
        for key in sorted(list(unresolved)):
            template = computed_fields[key]
            out = TEMPLATE_RE.sub(repl_factory(resolved), template)
            if "{{" in out and "}}" in out:
                resolved_value = out
            else:
                resolved_value = out
                unresolved.discard(key)
                progressed = True
            resolved[key] = resolved_value
        if not unresolved:
            return resolved, []
        if not progressed:
            continue

    return resolved, sorted(list(unresolved))

def validate_types(schema: Dict[str, Any], data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    fields = schema.get("fields", {})
    for name, meta in fields.items():
        if meta.get("computed"):
            continue 
        expected = meta.get("type")
        if name not in data:
            errors.append(f"Missing required field: {name}")
            continue
        val = data[name]
        if expected == "string":
            if not isinstance(val, str):
                errors.append(f"Field {name} expected string, got {type(val).__name__}")
        elif expected == "number":
            if not isinstance(val, (int, float)):
                errors.append(f"Field {name} expected number, got {type(val).__name__}")
        elif expected == "boolean":
            if not isinstance(val, bool):
                errors.append(f"Field {name} expected boolean, got {type(val).__name__}")
        else:
            errors.append(f"Unknown type for field {name}: {expected}")
    return errors

def execute_rules(rules: List[Dict[str, Any]], data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    for rule in rules:
        try:
            if rule.get("level") != "field":
                continue  
            field = rule.get("field")
            if field not in data:
                errors.append(f"Rule {rule.get('id')} references missing field {field}")
                continue
            value = data[field]
            condition = rule.get("condition", "True")
            result = safe_eval_expr(condition, {"value": value, "data": data})
            if not result and rule.get("action") == "validate":
                errors.append(f"Rule {rule.get('id')} failed for field {field}: condition `{condition}` is False")
            errors.append(f"Rule {rule.get('id')} has unsafe/invalid expression: {e}")
        except Exception as e:
            errors.append(f"Rule {rule.get('id')} execution error: {e}")
    return errors

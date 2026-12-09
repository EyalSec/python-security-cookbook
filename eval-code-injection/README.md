# eval and code injection in Python

**Is eval safe in Python? How do I avoid code injection?** Do not pass outside input to `eval`, `exec` or `compile`. For literals use `ast.literal_eval`; for expressions, parse them yourself or use a small evaluator over an allow-list of operations.

## Vulnerable

```python
def calc(expr: str):
    # VULNERABLE: __import__('os').system('id') is a valid "expression"
    return eval(expr)
```

## Fixed

```python
import ast
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

def calc(expr: str):
    # FIXED: only numbers and + - * /
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("not allowed")
    return ev(ast.parse(expr, mode="eval"))
```

`test_eval_code_injection.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest eval-code-injection
```

## Catching it at runtime

eyalsec-guard's `code` category reports every string your code evaluates, with the line, and block mode stops it. es-python shows whether the string came from a request, a file or a model's output. More: [eval and code injection in Python](https://eyalsec.com/docs/python-deserialization-code-injection).

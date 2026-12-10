# Security checks in a pytest suite

**How do I find security bugs with pytest?** Let the tests you already have do it. A functional test exercises real code paths; if one of them reaches `eval`, a shell, a pickle load or an unexpected host, that is a finding. The [pytest-eyalsec-guard](https://pypi.org/project/pytest-eyalsec-guard/) plugin watches those operations while the tests run and can fail the test that performs one.

## Vulnerable

```python
def total(prices: dict, formula: str) -> float:
    # VULNERABLE: the formula ("a + b * 2") is evaluated as Python
    return eval(formula, {"__builtins__": {}}, dict(prices))
```

## Fixed

```python
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

def total(prices: dict, formula: str) -> float:
    # FIXED: parse the formula and walk it, allowing numbers, names and + - * /
    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in prices:
            return prices[node.id]
        raise ValueError("not allowed in a formula")
    return walk(ast.parse(formula, mode="eval"))
```

Both pass the functional test in `test_totals.py`. Run the same file with the plugin and the vulnerable one fails, with a traceback that ends at the `eval`:

```bash
pip install pytest-eyalsec-guard
pytest security-tests-with-pytest/test_totals.py                                      # 2 passed
pytest security-tests-with-pytest/test_totals.py --eyalsec-guard-block=code,command   # 1 failed, 1 passed
```

`test_security_gate.py` runs exactly these commands and asserts on the results.

## How do I run security checks while my Python tests run?

- `pytest --eyalsec-guard` lists, per test, the commands, evaluated strings, pickle loads and connections it performed.
- `pytest --eyalsec-guard-block=command,code,deserialization,network` turns them into failures; `--eyalsec-guard-allow-command '^git$'` allows the ones you expect.
- `pytest --eyalsec-guard-deps` adds what each installed dependency did during the run.
- Static checks fit the same job: `bandit -r .` and `pip-audit` next to `pytest`.

## Catching it at runtime

`es-python -m pytest` runs the same suite and reports each test in which request data reached a query, command, file path or deserializer, with the source, the sink and the call path. More: [security testing for Python](https://eyalsec.com/docs/python-security-testing).

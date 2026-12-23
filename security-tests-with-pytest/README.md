# Security checks in a pytest suite

**How do I find security bugs with pytest?** Let the tests you already have do it. A functional test exercises real code paths; if one of them reaches `eval`, a shell, a pickle load or an unexpected host, that is a finding. Python raises an audit event for each of those operations, so a few lines in `conftest.py` can watch them while the tests run and fail the test that performs one.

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

Both pass the functional test in `test_totals.py`. Run the same file with the gate in [`conftest.py`](conftest.py) switched on and the vulnerable one fails, with a traceback that ends at the `eval`:

```bash
pytest security-tests-with-pytest/test_totals.py                   # 2 passed
SECURITY_GATE=1 pytest security-tests-with-pytest/test_totals.py   # 1 failed, 1 passed
```

`test_security_gate.py` runs exactly these commands and asserts on the results.

## The gate

```python
def _audit(event, args):
    if _gate["in_test"] and event == "exec" and args[0].co_filename == "<string>":
        raise SecurityGateError("security gate: a string was run as Python code")

if os.environ.get("SECURITY_GATE") == "1":
    sys.addaudithook(_audit)          # standard library, Python 3.8+
```

An autouse fixture sets `in_test` around each test, so only code the test exercises is checked.

## How do I run security checks while my Python tests run?

- Add the events you care about to the gate: `subprocess.Popen` and `os.system` for commands, `pickle.find_class` for pickle loads, `socket.connect` for connections, each with an allow-list of the ones you expect.
- Keep the gate opt-in (an environment variable, as here) so the plain run and the gated run can both be CI jobs.
- Static checks fit the same job: `bandit -r .` and `pip-audit` next to `pytest`.

## Catching it at runtime

es-python runs an existing pytest suite as well (`es-python -m pytest`): every test that drives outside data into a query, a command, a file path, a deserializer or an outbound connection produces an event, with the test's call path. More: [security testing for Python](https://eyalsec.com/docs/python-security-testing).

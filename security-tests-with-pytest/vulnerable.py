def total(prices: dict, formula: str) -> float:
    # VULNERABLE: the formula ("a + b * 2") is evaluated as Python
    return eval(formula, {"__builtins__": {}}, dict(prices))

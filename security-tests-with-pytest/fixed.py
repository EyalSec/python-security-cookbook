import ast
import operator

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

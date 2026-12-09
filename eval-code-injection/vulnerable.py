def calc(expr: str):
    # VULNERABLE: __import__('os').system('id') is a valid "expression"
    return eval(expr)

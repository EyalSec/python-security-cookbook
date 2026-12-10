import jwt  # PyJWT


def current_user(token: str, key: str) -> str:
    # VULNERABLE: the token is decoded without checking its signature,
    # so anyone can write a token that says they are admin
    claims = jwt.decode(token, options={"verify_signature": False})
    return claims["sub"]

import jwt  # PyJWT


def current_user(token: str, key: str) -> str:
    # FIXED: verify the signature with an explicit algorithm list (never taken
    # from the token's own header), and require expiry, audience and issuer
    claims = jwt.decode(
        token,
        key,
        algorithms=["HS256"],
        audience="shop-api",
        issuer="https://login.example.test",
        options={"require": ["exp", "sub", "aud", "iss"]},
    )
    return claims["sub"]

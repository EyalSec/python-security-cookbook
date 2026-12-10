# JWT verification in Python

**How do I verify a JWT correctly in Python?** Verify the signature with your key and an explicit list of algorithms, and require the claims you rely on. The common mistakes are decoding without verification (`verify_signature: False`), taking the algorithm from the token's own header (which lets a token choose `none`), and not requiring `exp`, `aud` and `iss`.

## Vulnerable

```python
import jwt  # PyJWT

def current_user(token: str, key: str) -> str:
    # VULNERABLE: decoded without checking the signature
    claims = jwt.decode(token, options={"verify_signature": False})
    return claims["sub"]
```

## Fixed

```python
def current_user(token: str, key: str) -> str:
    # FIXED: explicit algorithms, and expiry, audience and issuer are required
    claims = jwt.decode(
        token, key,
        algorithms=["HS256"],
        audience="shop-api",
        issuer="https://login.example.test",
        options={"require": ["exp", "sub", "aud", "iss"]},
    )
    return claims["sub"]
```

`test_jwt_verification.py` forges two admin tokens (one unsigned with `alg: none`, one signed with another key): the vulnerable form accepts both, the fixed form refuses both, and also refuses expired tokens, tokens for another audience and tokens with no expiry.

```bash
pip install -r ../requirements.txt
pytest jwt-verification
```

Also: keep the signing key out of the code (environment or a secret store), make it long and random (`secrets.token_urlsafe(48)`), and with RS256 or ES256 list only that algorithm so a public key can never be used as an HMAC secret.

## Catching it at runtime

Token checks are logic, so cover them with tests like these. What a forged identity then does inside the application (the queries, commands and file paths its requests reach) is what es-python reports and blocks: [Python security guides](https://eyalsec.com/docs/python-security-guides).

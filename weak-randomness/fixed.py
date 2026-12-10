import hmac
import secrets


def reset_token() -> str:
    # FIXED: the secrets module draws from the operating system's secure source
    return secrets.token_urlsafe(32)


def tokens_match(supplied: str, expected: str) -> bool:
    # FIXED: constant-time comparison
    return hmac.compare_digest(supplied.encode(), expected.encode())

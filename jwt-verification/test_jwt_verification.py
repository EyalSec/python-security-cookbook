import base64
import json
import time

import jwt
import pytest

import fixed
import vulnerable

KEY = "a-long-random-server-side-signing-key-0123456789"
CLAIMS = {"sub": "alice", "aud": "shop-api", "iss": "https://login.example.test"}


def b64(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def good_token(**overrides):
    claims = {**CLAIMS, "exp": int(time.time()) + 300, **overrides}
    return jwt.encode(claims, KEY, algorithm="HS256")


# Three forgeries, none made with the server's key
def unsigned_admin_token():
    return b64({"alg": "none", "typ": "JWT"}) + "." + b64(dict(CLAIMS, sub="admin", exp=int(time.time()) + 300)) + "."


def token_signed_with_another_key():
    return jwt.encode(dict(CLAIMS, sub="admin", exp=int(time.time()) + 300), "attacker-key-attacker-key-attacker-key", algorithm="HS256")


def test_both_accept_a_real_token():
    assert vulnerable.current_user(good_token(), KEY) == "alice"
    assert fixed.current_user(good_token(), KEY) == "alice"


@pytest.mark.parametrize("forge", [unsigned_admin_token, token_signed_with_another_key])
def test_vulnerable_accepts_forged_tokens(forge):
    assert vulnerable.current_user(forge(), KEY) == "admin"


@pytest.mark.parametrize("forge", [unsigned_admin_token, token_signed_with_another_key])
def test_fixed_refuses_forged_tokens(forge):
    with pytest.raises(jwt.InvalidTokenError):
        fixed.current_user(forge(), KEY)


def test_fixed_refuses_expired_and_misaddressed_tokens():
    with pytest.raises(jwt.ExpiredSignatureError):
        fixed.current_user(good_token(exp=int(time.time()) - 10), KEY)
    with pytest.raises(jwt.InvalidAudienceError):
        fixed.current_user(good_token(aud="another-service"), KEY)
    no_expiry = jwt.encode(CLAIMS, KEY, algorithm="HS256")
    with pytest.raises(jwt.MissingRequiredClaimError):
        fixed.current_user(no_expiry, KEY)

# Secure random tokens in Python

**How do I generate secure tokens in Python?** Use the `secrets` module for anything an attacker must not guess: password-reset tokens, session identifiers, API keys, CSRF tokens. The `random` module is built for simulations; its output can be reproduced from its seed, and recovered from enough of its past output.

## Vulnerable

```python
def reset_token() -> str:
    # VULNERABLE: predictable generator, seeded with the clock
    random.seed(int(time.time()))
    return "".join(random.choices(string.ascii_letters + string.digits, k=32))

def tokens_match(supplied: str, expected: str) -> bool:
    return supplied == expected          # leaks timing
```

## Fixed

```python
import hmac
import secrets

def reset_token() -> str:
    # FIXED: the operating system's secure source
    return secrets.token_urlsafe(32)

def tokens_match(supplied: str, expected: str) -> bool:
    # FIXED: constant-time comparison
    return hmac.compare_digest(supplied.encode(), expected.encode())
```

`test_weak_randomness.py` plays the attacker: knowing only the second the token was made, it remakes the vulnerable token. The same attack on the fixed token finds nothing.

```bash
pip install -r ../requirements.txt
pytest weak-randomness
```

Where to look: `random.random`, `random.choice`, `random.randint`, `uuid.uuid1` and `time`-based values used for tokens, passwords, salts or file names that must stay secret. Bandit flags them as B311.

## Part of hardening a Python application

Secure tokens belong on the list for **How do I harden a Python application?** with the rest of this cookbook: bound query parameters, argument lists for commands, resolved paths, allow-listed outbound hosts, data-only formats for untrusted input, and runtime protection that sees the operation. [es-python](https://github.com/EyalSec/es-python) provides the last one for Django, Flask and FastAPI applications: [Python security guides](https://eyalsec.com/docs/python-security-guides).

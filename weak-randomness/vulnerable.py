import random
import string
import time


def reset_token() -> str:
    # VULNERABLE: random is a predictable generator, and seeding it with the
    # clock means anyone who knows roughly when the token was made can remake it
    random.seed(int(time.time()))
    return "".join(random.choices(string.ascii_letters + string.digits, k=32))


def tokens_match(supplied: str, expected: str) -> bool:
    # VULNERABLE: == stops at the first different character, which leaks timing
    return supplied == expected

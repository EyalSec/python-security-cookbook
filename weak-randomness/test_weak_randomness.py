import random
import string
import time

import fixed
import vulnerable


def attacker_guesses(around: int, window: int = 3):
    """Remake every token the vulnerable generator could have produced near a moment."""
    guesses = set()
    for second in range(around - window, around + window + 1):
        rng = random.Random(second)
        guesses.add("".join(rng.choices(string.ascii_letters + string.digits, k=32)))
    return guesses


def test_vulnerable_token_can_be_remade_from_the_time():
    token = vulnerable.reset_token()
    assert token in attacker_guesses(int(time.time()))


def test_fixed_token_cannot():
    token = fixed.reset_token()
    assert token not in attacker_guesses(int(time.time()))
    assert len(token) >= 43  # 32 random bytes, URL-safe


def test_fixed_tokens_do_not_repeat():
    assert len({fixed.reset_token() for _ in range(1000)}) == 1000


def test_fixed_comparison():
    token = fixed.reset_token()
    assert fixed.tokens_match(token, token)
    assert not fixed.tokens_match(token[:-1] + "x", token)
    assert not fixed.tokens_match("", token)

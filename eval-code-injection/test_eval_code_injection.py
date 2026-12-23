import os

import pytest
import vulnerable, fixed

ATTACK = "__import__('os').getpid()"  # harmless stand-in for os.system(...)


def test_vulnerable_evaluates_code():
    # the "expression" imported a module and called a function in this process
    assert vulnerable.calc(ATTACK) == os.getpid()


def test_fixed_rejects_code_and_computes_math():
    with pytest.raises(ValueError):
        fixed.calc(ATTACK)
    assert fixed.calc("2 * (3 + 4)") == 14

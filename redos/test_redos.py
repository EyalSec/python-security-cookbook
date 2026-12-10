import subprocess
import sys
from pathlib import Path

import pytest

import fixed
import vulnerable

HERE = Path(__file__).parent
ATTACK = "a" * 40 + "!"   # 41 characters


@pytest.mark.parametrize("module", [vulnerable, fixed])
def test_both_agree_on_ordinary_input(module):
    assert module.is_valid_title("Quarterly report 2026")
    assert not module.is_valid_title("drop; table")


def check_in_a_subprocess(module: str, timeout: float):
    code = f"import {module}; print({module}.is_valid_title({ATTACK!r}))"
    return subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True, timeout=timeout)


def test_vulnerable_pattern_does_not_finish_on_41_characters():
    with pytest.raises(subprocess.TimeoutExpired):
        check_in_a_subprocess("vulnerable", timeout=2)


def test_fixed_pattern_answers_at_once():
    assert check_in_a_subprocess("fixed", timeout=10).stdout.strip() == "False"
    assert not fixed.is_valid_title("a" * 100000 + "!")  # the length cap answers first

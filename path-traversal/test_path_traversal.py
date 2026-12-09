import pytest
import vulnerable, fixed

ATTACK = "../secret.txt"

def test_vulnerable_reads_outside():
    assert vulnerable.read(ATTACK).strip() == "SECRET"

def test_fixed_blocks_outside():
    with pytest.raises(PermissionError):
        fixed.read(ATTACK)
    assert fixed.read("hello.txt").strip() == "hello"

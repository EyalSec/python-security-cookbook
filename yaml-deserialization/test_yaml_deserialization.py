import os
import pytest
import yaml
import vulnerable, fixed

ATTACK = "!!python/object/apply:os.getpid []"

def test_vulnerable_calls_a_function():
    assert vulnerable.parse(ATTACK) == os.getpid()

def test_fixed_refuses():
    with pytest.raises(yaml.constructor.ConstructorError):
        fixed.parse(ATTACK)
    assert fixed.parse("a: [1, 2]") == {"a": [1, 2]}

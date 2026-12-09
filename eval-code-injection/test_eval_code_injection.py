import pytest
import eyalsec_guard
import vulnerable, fixed

ATTACK = "__import__('os').getpid()"

def test_vulnerable_evaluates_code():
    g = eyalsec_guard.install(sink=lambda e: None)
    try:
        vulnerable.calc(ATTACK)
    finally:
        eyalsec_guard.uninstall()
    assert any(e.category == "code" for e in g.events)

def test_fixed_rejects_code_and_computes_math():
    with pytest.raises(ValueError):
        fixed.calc(ATTACK)
    assert fixed.calc("2 * (3 + 4)") == 14

import pytest
import eyalsec_guard
import vulnerable, fixed

ATTACK = "127.0.0.1; echo INJECTED"

def test_vulnerable_runs_a_shell_with_the_attack():
    g = eyalsec_guard.install(sink=lambda e: None)
    try:
        vulnerable.ping(ATTACK)
    finally:
        eyalsec_guard.uninstall()
    assert any("echo INJECTED" in e.detail for e in g.events if e.category == "command")

def test_fixed_rejects_the_attack():
    with pytest.raises(ValueError):
        fixed.ping(ATTACK)

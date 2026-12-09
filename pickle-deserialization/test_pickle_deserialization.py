import os
import pickle
import pytest
import eyalsec_guard
import vulnerable, fixed

class Evil:
    def __reduce__(self):
        return (os.getpid, ())  # harmless stand-in for os.system

def test_vulnerable_calls_a_function_while_loading():
    g = eyalsec_guard.install(sink=lambda e: None)
    try:
        assert vulnerable.load_session(pickle.dumps(Evil())) == os.getpid()
    finally:
        eyalsec_guard.uninstall()
    assert any(e.detail.endswith("getpid") for e in g.events if e.category == "deserialization")

def test_fixed_refuses_the_class():
    with pytest.raises(pickle.UnpicklingError):
        fixed.load_legacy(pickle.dumps(Evil()))
    assert fixed.load_legacy(pickle.dumps({"a": [1, 2]})) == {"a": [1, 2]}

import os
import pickle
import pytest
import vulnerable, fixed

class Evil:
    def __reduce__(self):
        return (os.getpid, ())  # harmless stand-in for os.system

def test_vulnerable_calls_a_function_while_loading():
    # the "session" is the return value of a function the pickle chose to call
    assert vulnerable.load_session(pickle.dumps(Evil())) == os.getpid()

def test_fixed_refuses_the_class():
    with pytest.raises(pickle.UnpicklingError):
        fixed.load_legacy(pickle.dumps(Evil()))
    assert fixed.load_legacy(pickle.dumps({"a": [1, 2]})) == {"a": [1, 2]}

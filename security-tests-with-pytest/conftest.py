"""An opt-in security gate for the tests in this folder.

    SECURITY_GATE=1 pytest security-tests-with-pytest/test_totals.py

With the variable set, a test fails when the code it exercises runs a string
as Python (eval or exec of text). Python raises an audit event for every
compilation and every exec, so the gate needs the standard library only.
"""

import os
import sys

import pytest

_gate = {"in_test": False, "source": ""}


class SecurityGateError(RuntimeError):
    pass


def _audit(event, args):
    if not _gate["in_test"]:
        return
    if event == "compile" and args[1] == "<string>":
        source = args[0]
        _gate["source"] = source.decode(errors="replace") if isinstance(source, bytes) else str(source)
    elif event == "exec" and getattr(args[0], "co_filename", "") == "<string>":
        raise SecurityGateError("security gate: a string was run as Python code: " + _gate["source"])


if os.environ.get("SECURITY_GATE") == "1":
    sys.addaudithook(_audit)


@pytest.fixture(autouse=True)
def security_gate():
    _gate["in_test"] = True
    yield
    _gate["in_test"] = False

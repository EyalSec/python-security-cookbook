"""Which request parameter reached which command.

Wrap a request handler with ``traced(handler)``. Python raises an audit event
for every process a program starts (``subprocess.Popen``, ``os.system``) with
the full command line. While a request is handled, each command is compared
with the request's parameter values; a command that contains one is a flow
from that parameter to that operation. Standard library only.
"""

import contextvars
import os
import subprocess
import sys

_request = contextvars.ContextVar("traced_request", default=None)
_OWN_FILES = (subprocess.__file__, __file__)


def _site():
    """file:line of the application code that started the command."""
    frame = sys._getframe(2)
    while frame is not None and frame.f_code.co_filename in _OWN_FILES:
        frame = frame.f_back
    if frame is None:
        return "?"
    return f"{frame.f_code.co_filename}:{frame.f_lineno} in {frame.f_code.co_name}"


def _audit(event, args):
    request = _request.get()
    if request is None or event not in ("subprocess.Popen", "os.system"):
        return
    params, flows = request
    if event == "os.system":
        detail, through_a_shell = os.fsdecode(args[0]), True
    else:
        argv = args[1] if isinstance(args[1], (list, tuple)) else [args[1]]
        detail = " ".join(os.fsdecode(a) for a in argv)
        through_a_shell = detail.startswith(("/bin/sh -c", "sh -c"))
    for name, value in params.items():
        if value and str(value) in detail:
            flows.append({
                "parameter": name,
                "value": str(value),
                "operation": event,                 # subprocess.Popen or os.system
                "detail": detail,                   # the command that ran
                "through_a_shell": through_a_shell,
                "site": _site(),                    # file:line of your code
            })


sys.addaudithook(_audit)  # once per process; it does nothing outside traced()


def traced(handler):
    def wrapper(params: dict):
        flows = []
        token = _request.set((params, flows))
        try:
            return handler(params), flows
        finally:
            _request.reset(token)

    return wrapper

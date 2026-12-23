import contextvars
import importlib
import os
import re
import sys

# What no plugin of ours should do while it is being imported.
COMMAND_EVENTS = {"os.system", "subprocess.Popen", "os.exec", "os.posix_spawn", "os.spawn"}
NETWORK_EVENTS = {"socket.connect"}

_policy = contextvars.ContextVar("import_policy", default=None)


class ImportBlocked(RuntimeError):
    """A package tried a blocked operation while it was being imported."""

    def __init__(self, package, operation, detail, site):
        super().__init__(f"{package}: blocked {operation}: {detail} ({site})")
        self.package, self.operation, self.detail, self.site = package, operation, detail, site


def _text(value):
    if isinstance(value, (list, tuple)):
        return " ".join(_text(v) for v in value)
    return os.fsdecode(value) if isinstance(value, (bytes, os.PathLike)) else str(value)


def _audit(event, args):
    policy = _policy.get()
    if policy is None:
        return
    package, allow_commands, allow_hosts = policy
    if event in COMMAND_EVENTS:
        detail = _text(args[1] if event == "subprocess.Popen" else args[0])
        if any(re.search(pattern, detail) for pattern in allow_commands):
            return
    elif event in NETWORK_EVENTS:
        address = args[1]
        detail = _text(address[0] if isinstance(address, tuple) else address)
        if detail in allow_hosts:
            return
    else:
        return
    caller = sys._getframe(1)  # the line of the package that made the call
    site = f"{caller.f_code.co_filename}:{caller.f_lineno}"
    raise ImportBlocked(package, event, detail, site)


sys.addaudithook(_audit)  # once per process; it does nothing outside load_plugin()


def load_plugin(name: str, allow_commands=(), allow_hosts=("localhost", "127.0.0.1", "::1")):
    """Import a package with a policy on what its code may do meanwhile.

    FIXED: Python raises an audit event before it starts a process or opens a
    connection. While the import runs, an event that is not on the allow-lists
    raises ImportBlocked, so the operation never happens, and the exception
    names the package, the operation, the command or host, and the line.
    """
    token = _policy.set((name, tuple(allow_commands), tuple(allow_hosts)))
    try:
        return importlib.import_module(name)
    finally:
        _policy.reset(token)

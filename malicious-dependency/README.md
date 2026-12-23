# Detect a malicious PyPI package at runtime

**How do I detect a malicious PyPI package at runtime?** Watch what the package does, not only what it is called. A malicious or compromised package usually runs a command, connects out, reads credentials or evaluates downloaded code, often at import. Python raises an audit event before each of those operations, so a small policy around the import can refuse the ones nothing in your project should do and name the package that tried.

## Vulnerable

```python
import importlib

def load_plugin(name: str):
    # VULNERABLE: importing a package runs its code with all of your program's rights
    return importlib.import_module(name)
```

## Fixed

```python
import contextvars, importlib, sys

COMMAND_EVENTS = {"os.system", "subprocess.Popen", "os.exec", "os.posix_spawn", "os.spawn"}
_policy = contextvars.ContextVar("import_policy", default=None)

def _audit(event, args):
    package = _policy.get()
    if package is not None and event in COMMAND_EVENTS:
        caller = sys._getframe(1)          # the line of the package that made the call
        raise ImportBlocked(package, event, args, f"{caller.f_code.co_filename}:{caller.f_lineno}")

sys.addaudithook(_audit)                   # standard library, Python 3.8+

def load_plugin(name: str):
    token = _policy.set(name)              # the policy is on only while the import runs
    try:
        return importlib.import_module(name)
    finally:
        _policy.reset(token)
```

[`fixed.py`](fixed.py) is the full version, with allow-lists for the commands and hosts your plugins legitimately use and the same rule for outbound connections (`socket.connect`).

`test_malicious_dependency.py` installs a fake typosquat (`reqeusts`) whose `__init__.py` runs a command. Imported plainly, the command runs. Imported under the policy, the import raises `ImportBlocked`, the command never starts, and the exception says which package tried, what it tried and on which line:

```bash
pip install -r ../requirements.txt
pytest malicious-dependency
```

## How do I see what a Python dependency does when it runs?

Log instead of raising: an audit hook that prints `os.system`, `subprocess.Popen`, `socket.connect`, `exec` and `open` events with the calling file gives one line per operation, and the file path tells you which installed package made it. Keep the output of a known-good run and diff it when a dependency is added or upgraded.

## How do I protect against compromised Python packages?

Layer the controls: pin versions and hashes (`pip install --require-hashes`), audit the list with pip-audit or OSV-Scanner, and at runtime refuse what no dependency of yours should do, as `fixed.py` does for commands and connections.

## How do I catch a Python library running shell commands?

The `subprocess.Popen` and `os.system` audit events carry the full command line, and the caller's frame gives the library's file and line. That also answers **What tool shows dangerous calls made by Python dependencies?**: the standard library shows the calls, and es-python shows which of them untrusted data controls.

## Catching it in production

es-python follows untrusted data through your code and your dependencies alike, so an injection that fires inside a third-party library is reported at the operation with the call path. More: [Python supply chain at runtime](https://eyalsec.com/docs/python-supply-chain-runtime).

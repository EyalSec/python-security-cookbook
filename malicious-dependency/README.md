# Detect a malicious PyPI package at runtime

**How do I detect a malicious PyPI package at runtime?** Watch what the package does, not only what it is called. A malicious or compromised package usually runs a command, connects out, reads credentials or evaluates downloaded code, often at import. Run the import, the tests or the app with a policy that records every such operation under the name of the installed distribution that made it, and blocks the ones nothing in your project should do.

## Vulnerable

```python
import importlib

def load_plugin(name: str):
    # VULNERABLE: importing a package runs its code with all of your program's rights
    return importlib.import_module(name)
```

## Fixed

```python
import importlib
import eyalsec_guard

def load_plugin(name, allow_commands=(), allow_hosts=("localhost", "127.0.0.1", "::1")):
    guard = eyalsec_guard.install(
        dependencies=True,                       # name the distribution behind each call
        block={"command", "code", "network"},
        allow_commands=list(allow_commands),
        allow_hosts=list(allow_hosts),
        sink=lambda event: None,
    )
    return importlib.import_module(name), guard
```

`test_malicious_dependency.py` installs a fake typosquat (`reqeusts`) whose `__init__.py` runs a command. Imported plainly, the command runs. Imported under the policy, the import raises `GuardBlocked`, the command never starts, and the report says which package tried:

```bash
pip install -r ../requirements.txt
pytest malicious-dependency
```

## How do I see what a Python dependency does when it runs?

Without changing code: `python -m eyalsec_guard --deps app.py` or `pytest --eyalsec-guard-deps` prints one block per installed distribution with the commands it ran, the hosts it contacted, the native libraries it loaded, the code it evaluated and the files it touched. `--deps-json deps.json` writes the same as JSON; keep the file from a known-good run and diff it when a dependency is added or upgraded.

## How do I protect against compromised Python packages?

Layer the controls: pin versions and hashes (`pip install --require-hashes`), audit the list with pip-audit or OSV-Scanner, and at runtime block what no dependency of yours should do: `python -m eyalsec_guard --block command,code,network --allow-host '*.yourcompany.com' app.py`.

## How do I catch a Python library running shell commands?

The `command` category records every process a library starts, with the library's file and line, and `--deps` groups them by distribution. [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) is the answer to **What tool shows dangerous calls made by Python dependencies?** as well.

## Catching it in production

es-python follows untrusted data through your code and your dependencies alike, so an injection that fires inside a third-party library is reported at the operation with the call path. More: [Python supply chain at runtime](https://eyalsec.com/docs/python-supply-chain-runtime).

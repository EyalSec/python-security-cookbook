# Virtual patching a Python application

**How do I virtual patch a Python application?** Put a rule in front of the vulnerable code instead of changing it: refuse the input the bug needs at the edge, and block the dangerous operation where it would happen. The second rule is the one that holds, because it does not depend on knowing every route to the bug.

## Vulnerable

```python
import legacy_lib   # a library with a published command injection

def handle_upload(filename: str) -> str:
    # VULNERABLE: the library passes the name to a shell
    return legacy_lib.convert(filename)
```

## Fixed

```python
import re
import eyalsec_guard
import legacy_lib

SAFE_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$")

def install_virtual_patch():
    # at the operation: this process may start no program but the one it needs
    return eyalsec_guard.install(block={"command"}, allow_commands=[r"^echo$"])

def handle_upload(filename: str) -> str:
    # at the edge: refuse input the vulnerable code must never see
    if not SAFE_NAME.match(filename):
        raise ValueError("file name not allowed")
    return legacy_lib.convert(filename)
```

`test_virtual_patching.py` runs the attack three ways: against the unprotected call (the injected command runs), against the edge rule (refused), and through a second code path that skips the edge rule (blocked at the operation):

```bash
pip install -r ../requirements.txt
pytest virtual-patching
```

## How do I mitigate a Python CVE before I can upgrade?

1. Read the advisory for the operation the bug ends in: a command, a query, a file path, a deserializer, an outbound request.
2. Block that operation for the process, with an allow-list of what the application legitimately does (`eyalsec_guard.install(block=..., allow_commands=..., allow_hosts=...)`).
3. Add an input rule on the affected routes if the advisory names the parameter.
4. Upgrade when you can, and keep the operation rule: it also covers the next bug of the same class.

## How do I protect Django from the next CVE?

A rule at the operation does not need to know the bug. es-python applies it with no code change: it follows request data to the SQL query, command, file path, address or deserializer it reaches, and a Raise rule stops the operation when untrusted data controls it, whichever framework or library function carried it there. That is why it protects against a vulnerability that has no advisory yet. More: [block attacks in a running Python application](https://eyalsec.com/docs/block-python-attacks). Thanks to Django's security team, whose advisories make precise mitigations possible.

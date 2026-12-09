# Command injection in Python

**How do I prevent command injection in Python?** Call `subprocess.run([...])` with a list of arguments and the default `shell=False`, so input is never parsed by a shell; put `--` before user-supplied positional arguments so they cannot be read as options. Avoid `os.system` and `shell=True` with any outside value.

## Vulnerable

```python
import subprocess

def ping(host: str) -> int:
    # VULNERABLE: the shell parses ; | $( ) in host
    return subprocess.run(f"ping -c1 -W1 {host}", shell=True, capture_output=True).returncode
```

## Fixed

```python
import ipaddress
import subprocess

def ping(host: str) -> int:
    # FIXED: validate, then pass a list (no shell); "--" ends options
    ipaddress.ip_address(host)  # raises ValueError for anything that is not an IP
    return subprocess.run(["ping", "-c1", "-W1", "--", host], capture_output=True).returncode
```

`test_command_injection.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest command-injection
```

## Catching it at runtime

eyalsec-guard (`python -m eyalsec_guard app.py`) shows every command your program runs, with the line. es-python also shows that the `; echo INJECTED` came from the request, and can stop the call. More: [Command injection in Python](https://eyalsec.com/docs/python-command-injection).

# Check that sanitization worked

**How do I tell if sanitization worked in Python?** Test it where the value is used, not where it is cleaned. A sanitizer is correct only for the place its output ends up (a shell, a SQL statement, a file path, HTML), so the reliable check is to send attack payloads and look at the operation: which command the operating system was asked to run, which statement the database received, which path was opened.

## Vulnerable

```python
def clean(host: str) -> str:
    for bad in (";", "|", "&"):          # remove the characters that chain commands
        host = host.replace(bad, "")
    return host

def lookup(host: str) -> str:
    # VULNERABLE: the shell still expands $( ), backticks and newlines
    return subprocess.run("echo checking " + clean(host), shell=True, capture_output=True, text=True).stdout
```

## Fixed

```python
def lookup(host: str) -> str:
    # FIXED: no shell, so there is nothing to sanitize: the value is one argument
    return subprocess.run(["echo", "checking", host], capture_output=True, text=True).stdout

def lookup_through_a_shell(host: str) -> str:
    # FIXED, when a shell is unavoidable: shlex.quote
    return subprocess.run("echo checking " + shlex.quote(host), shell=True, capture_output=True, text=True).stdout
```

`test_sanitization_check.py` shows the sanitizer stopping the three payloads it was written for and being bypassed by three others, then checks both forms at the operation by recording what `subprocess.run` was asked to do: the vulnerable form hands the payload to a shell (`shell=True`), the fixed form runs one program with the payload as a single argument.

```bash
pip install -r ../requirements.txt
pytest sanitization-check
```

## The same check for other sinks

| Sink | Sanitizer that holds | How to check at the operation |
|------|----------------------|-------------------------------|
| Shell command | argument list, or `shlex.quote` | the arguments `subprocess.run` received, or the `subprocess.Popen` audit event |
| SQL | bound parameters | the statement the driver ran (`set_trace_callback`, `CaptureQueriesContext`) |
| File path | `resolve()` then `is_relative_to(base)` | the path that was opened |
| HTML | template autoescape | the rendered output |

## Catching it at runtime

es-python makes this check for every request: it follows the request value through your sanitizer to the operation and reports the flow when the value still controls the command, query or path there, so a sanitizer that can be bypassed shows up as an event with the payload that got through. More: [tracking untrusted input in Python](https://eyalsec.com/docs/python-untrusted-input).

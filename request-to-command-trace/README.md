# Trace request parameters to subprocess calls

**How do I trace request parameters to subprocess calls in Python?** Record the command at the moment the process starts, and compare it with the values of the request being handled. Python raises an audit event (`subprocess.Popen`, `os.system`) for every process a program starts, with the full command line, so no logging has to be added to the code that builds the command.

## Vulnerable

```python
def app(params: dict) -> str:
    # VULNERABLE: the "host" parameter becomes part of a shell command
    return subprocess.run("echo checking " + params.get("host", ""), shell=True, capture_output=True, text=True).stdout
```

## Fixed

```python
def app(params: dict) -> str:
    # FIXED: the parameter is one argument of one program
    return subprocess.run(["echo", "checking", params.get("host", "")], capture_output=True, text=True).stdout
```

## The trace

[`trace.py`](trace.py) wraps a handler, listens to those audit events with `sys.addaudithook` (standard library only) and returns, for each request, the flows it saw:

```python
output, flows = traced(vulnerable.app)({"host": "example.test; echo INJECTED", "lang": "en"})
# [{"parameter": "host", "operation": "subprocess.Popen",
#   "detail": "/bin/sh -c echo checking example.test; echo INJECTED",
#   "through_a_shell": True, "site": ".../vulnerable.py:6 in app"}]
```

```bash
pip install -r ../requirements.txt
pytest request-to-command-trace
```

## How do I know which user input reached os.system in my Python app?

The same wrapper answers it: `os.system` raises its own audit event, the record carries the command string, and the flow names the parameter whose value is inside it. For a one-off investigation, a `sys.addaudithook` function that prints the `os.system` and `subprocess.Popen` events does the same for the whole program.

## How do I see where user input reaches a dangerous function in Python?

Matching values, as this recipe does, finds the flows where the parameter arrives unchanged. es-python follows the data itself: it marks the request value where it enters and keeps following it through splits, joins, encodings and function calls to the command, query, file path or deserializer, then reports the source, the sink and the call path, with no wrapper and no code change. More: [tracking untrusted input in Python](https://eyalsec.com/docs/python-untrusted-input).

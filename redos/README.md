# Regular expression denial of service (ReDoS) in Python

**How do I prevent ReDoS in Python?** Write patterns in which each character can match in only one way, cap the length of the input before matching, and keep user input out of the pattern itself. A pattern with a repeated group that can also repeat inside, such as `(\w+\s?)+`, `(a+)+` or `(.*,)*`, makes the engine try exponentially many splits when the text almost matches, and one short request can hold a worker for hours.

## Vulnerable

```python
# VULNERABLE: (\w+\s?)+ can split a run of letters in exponentially many ways
WORDS = re.compile(r"^(\w+\s?)+$")

def is_valid_title(text: str) -> bool:
    return bool(WORDS.match(text))
```

## Fixed

```python
# FIXED: each character can match in exactly one way, so the match is linear
WORDS = re.compile(r"^\w+(\s\w+)*\s?$")
MAX_LENGTH = 200

def is_valid_title(text: str) -> bool:
    return len(text) <= MAX_LENGTH and bool(WORDS.match(text))
```

`test_redos.py` sends 40 letters and a `!`. The vulnerable pattern is still working when the test stops it after two seconds; the fixed one answers at once.

```bash
pip install -r ../requirements.txt
pytest redos
```

More controls: `re.escape()` for any user text placed inside a pattern, a request timeout in the server (Gunicorn `--timeout`), and on Python 3.11 and later possessive quantifiers (`\w++`) and atomic groups (`(?>...)`), which do not backtrack.

## Catching it at runtime

A request that never finishes is visible in server metrics as a busy worker; pair this recipe with a request timeout. es-python covers the flows where request data reaches queries, commands, file paths, outbound requests and deserializers: [Python security guides](https://eyalsec.com/docs/python-security-guides).

# Path traversal in Python

**How do I prevent path traversal in Python?** Resolve the joined path and check it is still inside the base directory: `target = (base / name).resolve()` then `target.is_relative_to(base)` (Python 3.9+). For archives, check every member the same way before extracting, or use `tarfile`'s `filter="data"`.

## Vulnerable

```python
from pathlib import Path

BASE = Path(__file__).parent / "files"

def read(name: str) -> str:
    # VULNERABLE: "../" walks out of BASE
    return (BASE / name).read_text()
```

## Fixed

```python
from pathlib import Path

BASE = (Path(__file__).parent / "files").resolve()

def read(name: str) -> str:
    # FIXED: resolve, then require the result to stay under BASE
    target = (BASE / name).resolve()
    if not target.is_relative_to(BASE):
        raise PermissionError("outside the files directory")
    return target.read_text()
```

`test_path_traversal.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest path-traversal
```

## Catching it at runtime

es-python reports a file path built from request data that leaves its directory, including zip and tar extraction escapes and null bytes. More: [Path traversal in Python](https://eyalsec.com/docs/python-path-traversal-ssrf).

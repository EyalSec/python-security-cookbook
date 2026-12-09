# Unsafe pickle deserialization in Python

**Is pickle safe? How do I deserialize untrusted data in Python?** Never `pickle.loads` data from outside: loading a pickle can call any function. Use JSON (or another data-only format) for untrusted input; if you must read pickles, restrict classes with `Unpickler.find_class`.

## Vulnerable

```python
import pickle

def load_session(blob: bytes):
    # VULNERABLE: a crafted pickle runs code while loading
    return pickle.loads(blob)
```

## Fixed

```python
import io
import json
import pickle

def load_session(blob: bytes):
    # FIXED: data-only format
    return json.loads(blob)

class SafeUnpickler(pickle.Unpickler):
    ALLOWED = {("builtins", "dict"), ("builtins", "list"), ("builtins", "str"), ("builtins", "int")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"forbidden class {module}.{name}")
        return super().find_class(module, name)

def load_legacy(blob: bytes):
    return SafeUnpickler(io.BytesIO(blob)).load()
```

`test_pickle_deserialization.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest pickle-deserialization
```

## Catching it at runtime

eyalsec-guard names every class a pickle loads and can block the load. es-python reports untrusted data reaching `pickle`, `marshal`, PyYAML's unsafe loaders and jsonpickle. More: [Unsafe pickle deserialization in Python](https://eyalsec.com/docs/python-deserialization-code-injection).

# Unsafe YAML loading in Python

**Is yaml.load safe in Python?** Use `yaml.safe_load` for anything from outside. `yaml.load` with `Loader=yaml.Loader` or `UnsafeLoader` can construct arbitrary Python objects and call functions.

## Vulnerable

```python
import yaml

def parse(text: str):
    # VULNERABLE: !!python/object/apply runs a function
    return yaml.load(text, Loader=yaml.UnsafeLoader)
```

## Fixed

```python
import yaml

def parse(text: str):
    # FIXED: plain data only
    return yaml.safe_load(text)
```

`test_yaml_deserialization.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest yaml-deserialization
```

## Catching it at runtime

es-python reports untrusted data reaching PyYAML's unsafe loaders, `pickle`, `marshal` and jsonpickle. More: [Unsafe YAML loading in Python](https://eyalsec.com/docs/python-deserialization-code-injection).

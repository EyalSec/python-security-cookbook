# Server-side template injection (SSTI) in Python

**How do I prevent server-side template injection in Jinja2?** Never build a template from user input (`Template(user_text)` or `render_template_string(user_text)`); pass user input as a variable to a fixed template. If users must write templates, use Jinja2's `SandboxedEnvironment`.

## Vulnerable

```python
from jinja2 import Template

def greet(name: str) -> str:
    # VULNERABLE: the name becomes template code
    return Template("Hello " + name + "!").render()
```

## Fixed

```python
from jinja2 import Environment, select_autoescape
from jinja2.sandbox import SandboxedEnvironment

env = Environment(autoescape=select_autoescape())
GREETING = env.from_string("Hello {{ name }}!")

def greet(name: str) -> str:
    # FIXED: fixed template, user input is data
    return GREETING.render(name=name)

sandbox = SandboxedEnvironment()

def render_user_template(text: str, **ctx) -> str:
    return sandbox.from_string(text).render(**ctx)
```

`test_template_injection.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest template-injection
```

## Catching it at runtime

es-python reports request data reaching a template's source in Jinja2, Django templates, Mako and Tornado. More: [Server-side template injection (SSTI) in Python](https://eyalsec.com/docs/python-deserialization-code-injection).

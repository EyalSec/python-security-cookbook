from jinja2 import Template

def greet(name: str) -> str:
    # VULNERABLE: the name becomes template code
    return Template("Hello " + name + "!").render()

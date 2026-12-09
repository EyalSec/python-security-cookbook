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

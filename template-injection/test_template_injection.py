import pytest
from jinja2.exceptions import SecurityError
import vulnerable, fixed

def test_vulnerable_evaluates_expressions():
    assert vulnerable.greet("{{ 7 * 7 }}") == "Hello 49!"

def test_fixed_renders_literally():
    assert fixed.greet("{{ 7 * 7 }}") == "Hello {{ 7 * 7 }}!"

def test_sandbox_blocks_attribute_walks():
    with pytest.raises(SecurityError):
        fixed.render_user_template("{{ ''.__class__.__mro__[1].__subclasses__() }}")

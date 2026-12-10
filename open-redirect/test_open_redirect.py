import pytest

import fixed
import vulnerable

ATTACKS = [
    "https://evil.example/login",
    "//evil.example/login",          # scheme-relative: goes to evil.example
    "/\\evil.example",               # browsers read "\" as "/"
    "https:evil.example",
    "/\t/evil.example",              # browsers drop the tab
    "javascript:alert(1)",
]


@pytest.mark.parametrize("target", ATTACKS)
def test_vulnerable_redirects_off_site(target):
    assert vulnerable.after_login(target) == target


@pytest.mark.parametrize("target", ATTACKS)
def test_fixed_falls_back_to_the_home_page(target):
    assert fixed.after_login(target) == "/"


@pytest.mark.parametrize("target", ["/", "/account", "/orders?page=2#latest"])
def test_fixed_keeps_local_paths(target):
    assert fixed.after_login(target) == target

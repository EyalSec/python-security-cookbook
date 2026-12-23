import pytest

import fixed
import vulnerable

GOOD = b"<note>hello</note>"


def attack(secret_path) -> bytes:
    return (
        '<?xml version="1.0"?>'
        f'<!DOCTYPE note [<!ENTITY xxe SYSTEM "file://{secret_path}">]>'
        "<note>&xxe;</note>"
    ).encode()


@pytest.fixture
def secret(tmp_path):
    path = tmp_path / "secret.txt"
    path.write_text("TOP-SECRET database password")
    return path


def test_both_read_a_normal_document():
    assert vulnerable.read_text(GOOD) == "hello"
    assert fixed.read_text(GOOD) == "hello"


def test_vulnerable_parser_reads_the_local_file(secret):
    assert vulnerable.read_text(attack(secret)) == "TOP-SECRET database password"


def test_fixed_parser_refuses_the_document(secret):
    with pytest.raises(ValueError, match="DOCTYPE"):
        fixed.read_text(attack(secret))


def test_fixed_parser_refuses_before_anything_is_fetched(tmp_path):
    # the entity points at a file that does not exist: the fixed parser never
    # tries to open it, it stops at the DOCTYPE declaration
    with pytest.raises(ValueError, match="DOCTYPE"):
        fixed.read_text(attack(tmp_path / "missing.txt"))

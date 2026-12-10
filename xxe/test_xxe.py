import pytest

import eyalsec_guard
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


def test_guard_reports_the_file_the_parser_fetched(secret):
    guard = eyalsec_guard.install(sink=lambda event: None)
    try:
        vulnerable.read_text(attack(secret))
    finally:
        eyalsec_guard.uninstall()
    assert any(str(secret) in e.detail for e in guard.events if e.event == "urllib.Request")

import pytest

import eyalsec_guard
import fixed
import vulnerable

# The sanitizer removes ; | & so these three no longer start a second command.
CAUGHT = ["x; echo INJECTED", "x | echo INJECTED", "x && echo INJECTED"]
# These three still do: the shell runs the inner command and does the arithmetic.
BYPASSES = [
    "x $(echo INJECTED-$((40+2)))",   # command substitution
    "x `echo INJECTED-$((40+2))`",    # backticks
    "x\necho INJECTED-$((40+2))",     # a newline starts a new command
]


def injected_command_ran(output: str) -> bool:
    # a second command printed its own line, or the shell evaluated 40+2
    return "INJECTED" in output.splitlines()[1:] or "INJECTED-42" in output


@pytest.mark.parametrize("payload", CAUGHT)
def test_the_sanitizer_stops_the_payloads_it_was_written_for(payload):
    assert not injected_command_ran(vulnerable.lookup(payload))


@pytest.mark.parametrize("payload", BYPASSES)
def test_the_sanitizer_is_bypassed(payload):
    assert injected_command_ran(vulnerable.lookup(payload))


@pytest.mark.parametrize("payload", BYPASSES + CAUGHT)
def test_fixed_forms_treat_every_payload_as_text(payload):
    assert not injected_command_ran(fixed.lookup(payload))
    assert not injected_command_ran(fixed.lookup_through_a_shell(payload))


def commands_run(fn, payload):
    """What the operating system was asked to run: the place to check a sanitizer."""
    guard = eyalsec_guard.install(sink=lambda event: None)
    try:
        fn(payload)
    finally:
        eyalsec_guard.uninstall()
    return [e.detail for e in guard.events if e.category == "command"]


def test_check_sanitization_at_the_operation():
    payload = BYPASSES[0]
    # vulnerable: a shell received the payload as code
    assert commands_run(vulnerable.lookup, payload) == ["/bin/sh -c echo checking " + payload]
    # fixed: one program, and the payload is a single argument
    assert commands_run(fixed.lookup, payload) == ["echo checking " + payload]

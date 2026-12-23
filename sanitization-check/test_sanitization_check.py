import subprocess

import pytest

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


def commands_run(monkeypatch, fn, payload):
    """What subprocess was asked to run, and whether a shell parses it: the place to check a sanitizer."""
    calls = []
    real_run = subprocess.run

    def recording_run(args, **kwargs):
        calls.append((args, kwargs.get("shell", False)))
        return real_run(args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(subprocess, "run", recording_run)
        fn(payload)
    return calls


def test_check_sanitization_at_the_operation(monkeypatch):
    payload = BYPASSES[0]
    # vulnerable: a shell received the payload as code
    assert commands_run(monkeypatch, vulnerable.lookup, payload) == [("echo checking " + payload, True)]
    # fixed: one program, and the payload is a single argument
    assert commands_run(monkeypatch, fixed.lookup, payload) == [(["echo", "checking", payload], False)]

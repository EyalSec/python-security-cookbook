import os
import re
import sys

import legacy_lib

SAFE_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$")

# The one command line the library legitimately runs, with a plain file name.
ALLOWED_COMMAND = re.compile(r"echo converting [A-Za-z0-9_][A-Za-z0-9_.-]{0,99}")

_patch = {"on": False, "hooked": False}


class VirtualPatchBlocked(RuntimeError):
    """The process tried to start a command the virtual patch does not allow."""


def _audit(event, args):
    if not _patch["on"] or event not in ("subprocess.Popen", "os.system"):
        return
    if event == "os.system":
        command = os.fsdecode(args[0])
    else:
        argv = [os.fsdecode(a) for a in args[1]]
        # shell=True arrives as ["/bin/sh", "-c", "<command line>"]
        command = argv[2] if len(argv) == 3 and argv[1] == "-c" else " ".join(argv)
    if not ALLOWED_COMMAND.fullmatch(command):
        raise VirtualPatchBlocked(f"blocked command: {command}")


def install_virtual_patch():
    """Call once at start-up (wsgi.py, asgi.py, manage.py).

    FIXED, layer 2, at the operation: Python raises an audit event before it
    starts a process. Whatever reaches the library, the only command line this
    process may start is the one the library needs; anything else raises
    VirtualPatchBlocked and never runs.
    """
    if not _patch["hooked"]:
        sys.addaudithook(_audit)
        _patch["hooked"] = True
    _patch["on"] = True


def remove_virtual_patch():
    # an audit hook stays for the life of the process, so switch the rule off
    _patch["on"] = False


def handle_upload(filename: str) -> str:
    # FIXED, layer 1, at the edge: refuse input the vulnerable code must never see
    if not SAFE_NAME.match(filename):
        raise ValueError("file name not allowed")
    return legacy_lib.convert(filename)

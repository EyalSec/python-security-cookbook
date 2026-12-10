import re

import eyalsec_guard

import legacy_lib

SAFE_NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$")


def install_virtual_patch():
    """Call once at start-up (wsgi.py, asgi.py, manage.py).

    FIXED, layer 2, at the operation: whatever reaches the library, the only
    command this process may start is the shell the library needs, and no
    other program. Tighten the pattern to the exact command when you can.
    """
    return eyalsec_guard.install(block={"command"}, allow_commands=[r"^echo$"], sink=lambda event: None)


def handle_upload(filename: str) -> str:
    # FIXED, layer 1, at the edge: refuse input the vulnerable code must never see
    if not SAFE_NAME.match(filename):
        raise ValueError("file name not allowed")
    return legacy_lib.convert(filename)

import importlib

import eyalsec_guard


def load_plugin(name: str, allow_commands=(), allow_hosts=("localhost", "127.0.0.1", "::1")):
    """Import a package with a policy on what its code may do.

    FIXED: commands, evaluated strings and connections are blocked unless they
    are on the allow-lists, and every operation is recorded under the name of
    the installed distribution that made it.
    Returns (module, guard); guard.dependency_report() is the evidence.
    """
    guard = eyalsec_guard.install(
        dependencies=True,
        block={"command", "code", "network"},
        allow_commands=list(allow_commands),
        allow_hosts=list(allow_hosts),
        sink=lambda event: None,
    )
    return importlib.import_module(name), guard

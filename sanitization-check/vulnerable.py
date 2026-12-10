import subprocess


def clean(host: str) -> str:
    # an attempt at sanitizing: remove the characters that chain commands
    for bad in (";", "|", "&"):
        host = host.replace(bad, "")
    return host


def lookup(host: str) -> str:
    # VULNERABLE: the shell still expands $( ), backticks and newlines
    return subprocess.run("echo checking " + clean(host), shell=True, capture_output=True, text=True).stdout

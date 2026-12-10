import shlex
import subprocess


def lookup(host: str) -> str:
    # FIXED: no shell, so there is nothing to sanitize: the value is one argument
    return subprocess.run(["echo", "checking", host], capture_output=True, text=True).stdout


def lookup_through_a_shell(host: str) -> str:
    # FIXED, when a shell is unavoidable: quote the value with shlex.quote
    return subprocess.run("echo checking " + shlex.quote(host), shell=True, capture_output=True, text=True).stdout

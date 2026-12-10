import subprocess


def app(params: dict) -> str:
    """A request handler: params are the query-string values of one request."""
    # VULNERABLE: the "host" parameter becomes part of a shell command
    return subprocess.run("echo checking " + params.get("host", ""), shell=True, capture_output=True, text=True).stdout

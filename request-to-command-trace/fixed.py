import subprocess


def app(params: dict) -> str:
    # FIXED: the parameter is one argument of one program
    return subprocess.run(["echo", "checking", params.get("host", "")], capture_output=True, text=True).stdout

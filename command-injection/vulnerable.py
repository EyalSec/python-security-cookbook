import subprocess

def ping(host: str) -> int:
    # VULNERABLE: the shell parses ; | $( ) in host
    return subprocess.run(f"ping -c1 -W1 {host}", shell=True, capture_output=True).returncode

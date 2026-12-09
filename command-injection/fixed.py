import ipaddress
import subprocess

def ping(host: str) -> int:
    # FIXED: validate, then pass a list (no shell); "--" ends options
    ipaddress.ip_address(host)  # raises ValueError for anything that is not an IP
    return subprocess.run(["ping", "-c1", "-W1", "--", host], capture_output=True).returncode

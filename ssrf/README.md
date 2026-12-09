# SSRF in Python

**How do I prevent SSRF in Python?** Allow-list the hosts you fetch from, resolve the name yourself, refuse private, loopback, link-local and metadata addresses, and connect to the IP you checked (or disable redirects), so a redirect or DNS change cannot move the request inside your network.

## Vulnerable

```python
import urllib.request

def fetch(url: str) -> bytes:
    # VULNERABLE: any URL, including http://169.254.169.254/ and internal hosts
    return urllib.request.urlopen(url, timeout=3).read()
```

## Fixed

```python
import ipaddress
import socket
from urllib.parse import urlparse

ALLOWED_HOSTS = {"example.com"}

def check(url: str) -> str:
    u = urlparse(url)
    if u.scheme not in ("http", "https") or u.hostname not in ALLOWED_HOSTS:
        raise PermissionError("host not allowed")
    for info in socket.getaddrinfo(u.hostname, u.port or 443):
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            raise PermissionError("internal address")
    return url
```

`test_ssrf.py` shows the attack working on the vulnerable version and failing on the fixed one:

```bash
pip install -r ../requirements.txt
pytest ssrf
```

## Catching it at runtime

es-python checks the address the program really connects to, so a redirect or an internal hostname still counts. eyalsec-guard's `network` category lists every outbound connection with host and IP. More: [SSRF in Python](https://eyalsec.com/docs/python-path-traversal-ssrf).

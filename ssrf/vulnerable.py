import urllib.request

def fetch(url: str) -> bytes:
    # VULNERABLE: any URL, including http://169.254.169.254/ and internal hosts
    return urllib.request.urlopen(url, timeout=3).read()

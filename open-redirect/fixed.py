from urllib.parse import urlsplit


def after_login(next_url: str) -> str:
    """Where to send the browser after login: a path on this site only."""
    # FIXED: a local path starts with one "/", has no scheme and no host.
    # Browsers treat "\" like "/" and ignore tabs and newlines, so those are refused too.
    if not next_url or any(c in next_url for c in "\\\r\n\t"):
        return "/"
    parts = urlsplit(next_url)
    if parts.scheme or parts.netloc or not next_url.startswith("/") or next_url.startswith("//"):
        return "/"
    return next_url

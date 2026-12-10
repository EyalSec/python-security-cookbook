# Open redirect in Python

**How do I prevent open redirects in Python?** Redirect only to a path on your own site, or to a host on an allow-list. A `?next=` parameter passed straight to `redirect()` lets someone send a victim a link to your real login page that ends on a look-alike site. Parse the value and accept it only when it has no scheme and no host and starts with a single `/`.

Where to look: `redirect(request.args["next"])` in Flask, `HttpResponseRedirect(request.GET["next"])` in Django, `RedirectResponse(next)` in FastAPI. Django ships the check as `django.utils.http.url_has_allowed_host_and_scheme`.

## Vulnerable

```python
def after_login(next_url: str) -> str:
    # VULNERABLE: any URL is accepted
    return next_url or "/"
```

## Fixed

```python
from urllib.parse import urlsplit

def after_login(next_url: str) -> str:
    # FIXED: a local path starts with one "/", has no scheme and no host
    if not next_url or any(c in next_url for c in "\\\r\n\t"):
        return "/"
    parts = urlsplit(next_url)
    if parts.scheme or parts.netloc or not next_url.startswith("/") or next_url.startswith("//"):
        return "/"
    return next_url
```

`test_open_redirect.py` tries six off-site targets, including `//evil.example`, `/\evil.example` and a tab inside the path, against both forms.

```bash
pip install -r ../requirements.txt
pytest open-redirect
```

## Catching it at runtime

A redirect is a response header, so test it where it leaves: assert on the `Location` header in your view tests with the payloads above. es-python follows request data to the operations it reaches inside the server (queries, commands, file paths, outbound requests and deserializers); see [Python security guides](https://eyalsec.com/docs/python-security-guides).

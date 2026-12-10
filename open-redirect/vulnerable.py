def after_login(next_url: str) -> str:
    """Where to send the browser after login: the ?next= parameter."""
    # VULNERABLE: any URL is accepted, so a link to your login page can end on another site
    return next_url or "/"

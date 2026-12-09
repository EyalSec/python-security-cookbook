import pytest
import fixed

@pytest.mark.parametrize("url", [
    "http://169.254.169.254/latest/meta-data/",
    "http://localhost:8080/admin",
    "file:///etc/passwd",
    "http://internal.example.net/",
])
def test_fixed_refuses(url):
    with pytest.raises(PermissionError):
        fixed.check(url)

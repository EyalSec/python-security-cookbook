import sys

import pytest


def pytest_collectstart(collector):
    # every recipe has its own vulnerable.py and fixed.py: import the right pair
    if isinstance(collector, pytest.Module):
        for m in ("vulnerable", "fixed"):
            sys.modules.pop(m, None)
        d = str(collector.path.parent)
        if d in sys.path:
            sys.path.remove(d)
        sys.path.insert(0, d)

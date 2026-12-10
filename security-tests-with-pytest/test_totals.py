"""The ordinary functional tests. Both implementations pass them."""

import fixed
import vulnerable

PRICES = {"coffee": 3.0, "cake": 4.5}


def test_vulnerable_total():
    assert vulnerable.total(PRICES, "coffee * 2 + cake") == 10.5


def test_fixed_total():
    assert fixed.total(PRICES, "coffee * 2 + cake") == 10.5

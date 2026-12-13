import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sniper import classify_error  # noqa: E402


def test_capacity():
    assert classify_error("Out of host capacity") == "capacity"


def test_rate_limit():
    assert classify_error("429 Too Many Requests") == "rate_limit"


def test_limit():
    assert classify_error("LimitExceeded: ...") == "limit"


def test_other():
    assert classify_error("something else") == "other"

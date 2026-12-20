"""Focused tests for the cookie jar exercise."""

import pytest

from jar import Jar


def test_defaults_and_string():
    jar = Jar()
    assert jar.capacity == 12
    assert jar.size == 0
    assert str(jar) == ""
    jar.deposit(2)
    assert str(jar) == "🍪🍪"


def test_capacity_validation():
    with pytest.raises(ValueError):
        Jar(-1)
    with pytest.raises(ValueError):
        Jar(True)


def test_deposit_overflow_is_atomic():
    jar = Jar(3)
    jar.deposit(2)
    with pytest.raises(ValueError):
        jar.deposit(2)
    assert jar.size == 2


def test_withdraw_underflow_is_atomic():
    jar = Jar(3)
    jar.deposit(1)
    with pytest.raises(ValueError):
        jar.withdraw(2)
    assert jar.size == 1


def test_non_negative_integer_counts():
    jar = Jar(3)
    with pytest.raises(ValueError):
        jar.deposit(-1)
    with pytest.raises(ValueError):
        jar.withdraw(1)
    with pytest.raises(ValueError):
        jar.deposit(1.5)

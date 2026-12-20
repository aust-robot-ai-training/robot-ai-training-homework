"""A fixed-capacity cookie jar."""

from __future__ import annotations


class Jar:
    """Manage cookies stored in a jar with a read-only capacity."""

    def __init__(self, capacity: int = 12) -> None:
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 0:
            raise ValueError("capacity must be a non-negative integer")
        self._capacity = capacity
        self._size = 0

    def __str__(self) -> str:
        return "🍪" * self._size

    def deposit(self, n: int) -> None:
        """Add n cookies, rejecting invalid counts and overflow atomically."""
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError("deposit count must be a non-negative integer")
        if self._size + n > self._capacity:
            raise ValueError("cannot deposit more cookies than the jar can hold")
        self._size += n

    def withdraw(self, n: int) -> None:
        """Remove n cookies, rejecting invalid counts and underflow atomically."""
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError("withdraw count must be a non-negative integer")
        if n > self._size:
            raise ValueError("cannot withdraw more cookies than the jar contains")
        self._size -= n

    @property
    def capacity(self) -> int:
        """Return the jar's fixed cookie capacity."""
        return self._capacity

    @property
    def size(self) -> int:
        """Return the current number of cookies."""
        return self._size

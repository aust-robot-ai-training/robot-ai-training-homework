"""P16 | Cookie Jar — a capacity-limited cookie jar class."""

from __future__ import annotations


def _validate_non_negative_int(value, label):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} 必须是非负整数")


class Jar:
    def __init__(self, capacity=12):
        _validate_non_negative_int(capacity, "capacity")
        self._capacity = capacity
        self._size = 0

    def __str__(self):
        return "🍪" * self._size

    def deposit(self, n):
        _validate_non_negative_int(n, "deposit 数量")
        if self._size + n > self._capacity:
            raise ValueError("存入后会超过容量")
        self._size += n

    def withdraw(self, n):
        _validate_non_negative_int(n, "withdraw 数量")
        if n > self._size:
            raise ValueError("取出数量超过当前饼干数")
        self._size -= n

    @property
    def capacity(self):
        return self._capacity

    @property
    def size(self):
        return self._size


if __name__ == "__main__":
    j = Jar(3)
    j.deposit(2)
    print(str(j))
    j.withdraw(1)
    print(str(j))

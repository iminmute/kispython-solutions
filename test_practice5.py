"""
Тесты для практики 5 (совместимы с pytest, а также запускаются напрямую).
Запуск: py -3 -m pytest -q test_practice5.py
или:   py -3 test_practice5.py
"""

import math
import random
import pytest

from practice5 import (
    distance, bucketsort, binary_search, triangle_type,
    encode_rle, decode_rle, BankAccount, RaisesContext, raises, sort_spec
)


# =========================
# 1.1 distance (doctest-style + pytest)
# =========================

@pytest.mark.parametrize("x1,y1,x2,y2,expected", [
    (0, 0, 0, 0, 0.0),
    (0, 0, 3, 4, 5.0),
    (1, 2, 1, 2, 0.0),
    (-1, -1, 2, 3, 5.0),
    (0, 0, 1, 0, 1.0),
])
def test_distance_param(x1, y1, x2, y2, expected):
    assert distance(x1, y1, x2, y2) == pytest.approx(expected)


def test_distance_symmetry():
    for _ in range(100):
        x1, y1, x2, y2 = [random.uniform(-100, 100) for _ in range(4)]
        assert distance(x1, y1, x2, y2) == pytest.approx(distance(x2, y2, x1, y1))


# =========================
# 1.2 bucketsort
# =========================

@pytest.fixture
def random_arrays():
    rng = random.Random(0)
    cases = []
    for _ in range(100):
        k = rng.randint(1, 30)
        n = rng.randint(0, 60)
        cases.append(([rng.randint(0, k - 1) for _ in range(n)], k))
    return cases


def test_bucketsort_random(random_arrays):
    for arr, k in random_arrays:
        result = bucketsort(arr, k)
        sort_spec(arr, result)


def test_bucketsort_edges():
    assert bucketsort([], 10) == []
    assert bucketsort([0], 1) == [0]
    assert bucketsort([3, 2, 1, 0], 4) == [0, 1, 2, 3]


def test_bucketsort_invalid():
    with pytest.raises(ValueError):
        bucketsort([5], 3)


# =========================
# 1.3 raises (наш контекст) - проверяем
# =========================

def test_custom_raises():
    with raises(ZeroDivisionError):
        1 / 0


# =========================
# binary_search
# =========================

@pytest.mark.parametrize("arr,x,expected", [
    ([1, 3, 5, 7, 9, 11], 1, 0),
    ([1, 3, 5, 7, 9, 11], 11, 5),
    ([1, 3, 5, 7, 9, 11], 7, 3),
    ([1, 3, 5, 7, 9, 11], 2, -1),
    ([], 1, -1),
    ([5], 5, 0),
    ([5], 4, -1),
])
def test_binary_search(arr, x, expected):
    assert binary_search(arr, x) == expected


def test_binary_search_random():
    rng = random.Random(1)
    for _ in range(200):
        arr = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 50)))
        if arr:
            x = rng.choice(arr)
            idx = binary_search(arr, x)
            assert arr[idx] == x
        assert binary_search(arr, 1000) == -1


# =========================
# triangle_type
# =========================

@pytest.mark.parametrize("a,b,c,expected", [
    (3, 3, 3, "равносторонний"),
    (3, 3, 2, "равнобедренный"),
    (3, 4, 5, "разносторонний"),
    (5, 4, 3, "разносторонний"),
])
def test_triangle_type(a, b, c, expected):
    assert triangle_type(a, b, c) == expected


def test_triangle_type_invalid():
    with pytest.raises(ValueError):
        triangle_type(1, 2, 3)
    with pytest.raises(ValueError):
        triangle_type(-1, 2, 2)


# =========================
# RLE
# =========================

def test_rle_basic():
    data = b"ABBCCCDEF"
    assert decode_rle(encode_rle(data)) == data


def test_rle_random():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randint(0, 200)
        data = bytes(rng.randint(0, 3) for _ in range(n))
        assert decode_rle(encode_rle(data)) == data


def test_rle_empty():
    assert encode_rle(b"") == b""
    assert decode_rle(b"") == b""


# =========================
# BankAccount
# =========================

def test_bank_account_happy_path():
    acc = BankAccount("123", 100)
    acc.deposit(50)
    assert acc.balance == 150
    acc.withdraw(30)
    assert acc.balance == 120


def test_bank_account_errors():
    acc = BankAccount("123", 100)
    with pytest.raises(ValueError):
        acc.withdraw(1000)
    with pytest.raises(ValueError):
        acc.deposit(-1)
    with pytest.raises(ValueError):
        BankAccount("x", -10)


if __name__ == "__main__":
    # Запуск без pytest
    import sys
    try:
        import pytest as _pytest
        sys.exit(_pytest.main([__file__, "-q"]))
    except SystemExit:
        raise
    except Exception:
        # минимальный fallback
        test_distance_param(0, 0, 3, 4, 5.0)
        print("Basic tests ok (install pytest for full run)")

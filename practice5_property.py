"""
Property-based тестирование (hypothesis) для практики 5.
Если hypothesis не установлен, используются случайные тесты.
Запуск: py -3 practice5_property.py
"""

import random
import math

from practice5 import distance, encode_rle, decode_rle, bucketsort, sort_spec, binary_search

try:
    from hypothesis import given, strategies as st
    HAS_HYPOTHESIS = True
except Exception:
    HAS_HYPOTHESIS = False


def run_random_fallback():
    print("hypothesis не установлен, запускаю random property-tests")

    # distance свойства
    for _ in range(500):
        x1, y1, x2, y2 = [random.uniform(-1000, 1000) for _ in range(4)]
        d = distance(x1, y1, x2, y2)
        assert d >= 0
        assert math.isclose(d, distance(x2, y2, x1, y1), rel_tol=1e-9, abs_tol=1e-9)
        assert math.isclose(distance(x1, y1, x1, y1), 0.0, abs_tol=1e-9)
    # треугольное неравенство
    for _ in range(300):
        pts = [(random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(3)]
        (a,b),(c,d),(e,f) = pts
        assert distance(a,b,e,f) <= distance(a,b,c,d) + distance(c,d,e,f) + 1e-9

    # RLE roundtrip
    for _ in range(300):
        data = bytes(random.randint(0, 5) for _ in range(random.randint(0, 200)))
        assert decode_rle(encode_rle(data)) == data

    # bucketsort
    for _ in range(300):
        k = random.randint(1, 50)
        arr = [random.randint(0, k-1) for _ in range(random.randint(0, 100))]
        sort_spec(arr, bucketsort(arr, k))

    # binary search
    for _ in range(300):
        arr = sorted(random.randint(-100, 100) for _ in range(random.randint(0, 60)))
        if arr:
            x = random.choice(arr)
            idx = binary_search(arr, x)
            assert arr[idx] == x

    print("Random property tests passed")


if HAS_HYPOTHESIS:

    @given(st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False),
           st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False),
           st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False),
           st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False))
    def test_distance_properties(x1, y1, x2, y2):
        d = distance(x1, y1, x2, y2)
        assert d >= 0
        assert math.isclose(d, distance(x2, y2, x1, y1), rel_tol=1e-9, abs_tol=1e-9)

    @given(st.binary())
    def test_rle_roundtrip(data):
        assert decode_rle(encode_rle(data)) == data

    @given(st.lists(st.integers(min_value=0, max_value=20), min_size=0, max_size=100))
    def test_bucketsort_prop(arr):
        k = 21
        sort_spec(arr, bucketsort(arr, k))

    def run_hypothesis():
        test_distance_properties()
        test_rle_roundtrip()
        test_bucketsort_prop()
        print("Hypothesis tests passed")


if __name__ == "__main__":
    if HAS_HYPOTHESIS:
        run_hypothesis()
    else:
        run_random_fallback()

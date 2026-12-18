"""
Практическое занятие №5 — решения (исправления, тесты, контракты, мутации).
"""

import math
import random
import inspect
import ast
from contextlib import contextmanager


# =========================
# 1.1 Исправленная distance + doctest
# =========================

def distance(x1, y1, x2, y2):
    """
    Вычисляет евклидово расстояние между точками (x1, y1) и (x2, y2).

    >>> distance(0, 0, 0, 0)
    0.0
    >>> distance(0, 0, 3, 4)
    5.0
    >>> distance(1, 2, 1, 2)
    0.0
    >>> distance(-1, -1, 2, 3)
    5.0
    >>> distance(0, 0, 1, 0)
    1.0
    """
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


# =========================
# 1.2 Сортировка: исправление + тесты + спецификация
# =========================

def bucketsort(arr, k):
    """
    Сортировка подсчётом (bucket/counting sort) для целых чисел в диапазоне [0, k).
    Исправлено: обработка пустого массива, проверка диапазона.
    """
    if not arr:
        return []
    counts = [0] * k
    for x in arr:
        if x < 0 or x >= k:
            raise ValueError(f"value {x} out of range [0, {k})")
        counts[x] += 1
    sorted_arr = []
    for i in range(k):
        sorted_arr.extend([i] * counts[i])
    return sorted_arr


def is_sorted(arr):
    return all(arr[i] <= arr[i + 1] for i in range(len(arr) - 1))


def sort_spec(original, result):
    """Спецификация сортировки: результат отсортирован и является перестановкой исходного."""
    assert len(result) == len(original)
    assert is_sorted(result)
    # мультимножество совпадает
    from collections import Counter
    assert Counter(result) == Counter(original)


def test_bucketsort_random():
    for _ in range(500):
        k = random.randint(1, 50)
        n = random.randint(0, 100)
        arr = [random.randint(0, k - 1) for _ in range(n)]
        result = bucketsort(arr, k)
        sort_spec(arr, result)
    # граничные
    assert bucketsort([], 10) == []
    assert bucketsort([0], 1) == [0]
    assert bucketsort([3, 2, 1, 0], 4) == [0, 1, 2, 3]
    print("bucketsort tests passed")


# =========================
# 1.3 Контекстный менеджер raises
# =========================

class RaisesContext:
    def __init__(self, exc_type):
        self.exc_type = exc_type
        self.value = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            raise AssertionError(f"Expected {self.exc_type.__name__} to be raised")
        if not issubclass(exc_type, self.exc_type):
            return False
        self.value = exc_val
        return True


def raises(exc_type):
    return RaisesContext(exc_type)


# =========================
# Исправленные версии программ
# =========================

def binary_search(arr, x):
    """Исправленный бинарный поиск."""
    left = 0
    right = len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == x:
            return mid
        if arr[mid] < x:
            left = mid + 1
        else:
            right = mid - 1
    return -1


def triangle_type(a, b, c):
    """Определение типа треугольника по длинам сторон."""
    sides = sorted([a, b, c])
    if any(s <= 0 for s in sides):
        raise ValueError("Sides must be positive")
    if sides[0] + sides[1] <= sides[2]:
        raise ValueError("Not a triangle")
    a, b, c = sides
    if a == b == c:
        return "равносторонний"
    elif a == b or b == c or a == c:
        return "равнобедренный"
    else:
        return "разносторонний"


def encode_rle(data: bytes) -> bytes:
    """RLE-сжатие для bytes."""
    if not data:
        return b""
    encoded = bytearray()
    i = 0
    while i < len(data):
        count = 1
        while i + count < len(data) and data[i + count] == data[i] and count < 255:
            count += 1
        encoded.append(count)
        encoded.append(data[i])
        i += count
    return bytes(encoded)


def decode_rle(data: bytes) -> bytes:
    """RLE-распаковка для bytes."""
    if len(data) % 2 != 0:
        raise ValueError("Invalid RLE data")
    decoded = bytearray()
    i = 0
    while i < len(data):
        count = data[i]
        char = data[i + 1]
        decoded.extend([char] * count)
        i += 2
    return bytes(decoded)


class BankAccount:
    def __init__(self, account_number, balance=0):
        if balance < 0:
            raise ValueError("Initial balance cannot be negative")
        self.account_number = account_number
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance += amount
        return f"{amount} средств успешно зачислены на счет {self.account_number}"

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdraw amount must be positive")
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        self.balance -= amount
        return f"{amount} средств успешно сняты с счета {self.account_number}"

    def check_balance(self):
        return f"Баланс счета {self.account_number}: {self.balance}"


# =========================
# 3. Мутационное тестирование (прототип)
# =========================

class Mutator(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            # мутируем числовые константы
            choices = [node.value + 1, node.value - 1, 0, 1, -1]
            return ast.Constant(value=random.choice(choices))
        return node

    def visit_BinOp(self, node):
        self.generic_visit(node)
        # иногда меняем оператор
        if random.random() < 0.3:
            ops = [ast.Add(), ast.Sub(), ast.Mult(), ast.FloorDiv(), ast.Mod()]
            return ast.BinOp(left=node.left, op=random.choice(ops), right=node.right)
        return node

    def visit_Compare(self, node):
        self.generic_visit(node)
        if random.random() < 0.3 and node.ops:
            ops = [ast.Lt(), ast.LtE(), ast.Gt(), ast.GtE(), ast.Eq(), ast.NotEq()]
            node.ops = [random.choice(ops)]
        return node


def mutate_code(src):
    tree = ast.parse(src)
    Mutator().visit(tree)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)


def make_mutants(func, size=20):
    src = ast.unparse(ast.parse(inspect.getsource(func)))
    mutants = []
    attempts = 0
    while len(mutants) < size and attempts < size * 20:
        attempts += 1
        mutant = mutate_code(src)
        if mutant != src and mutant not in mutants:
            mutants.append(mutant)
    return mutants


def mut_test(func, test, size=20):
    survived = []
    mutants = make_mutants(func, size)
    for mutant in mutants:
        try:
            env = {}
            exec(mutant, globals(), env)
            # подменяем функцию в тесте по имени
            name = func.__name__
            globals()[name] = env[name]
            test()
            survived.append(mutant)
        except Exception:
            pass
        finally:
            globals()[func.__name__] = func
    return survived


# =========================
# Тесты
# =========================

def test_distance():
    assert distance(0, 0, 0, 0) == 0.0
    assert distance(0, 0, 3, 4) == 5.0
    assert distance(-1, -1, 2, 3) == 5.0
    print("distance tests passed")


def test_binary_search():
    arr = [1, 3, 5, 7, 9, 11]
    assert binary_search(arr, 1) == 0
    assert binary_search(arr, 11) == 5
    assert binary_search(arr, 7) == 3
    assert binary_search(arr, 2) == -1
    assert binary_search([], 1) == -1
    assert binary_search([5], 5) == 0
    assert binary_search([5], 4) == -1
    # random
    for _ in range(200):
        arr = sorted(random.randint(-100, 100) for _ in range(random.randint(0, 50)))
        if arr:
            x = random.choice(arr)
            idx = binary_search(arr, x)
            assert arr[idx] == x
        assert binary_search(arr, 1000) == -1
    print("binary_search tests passed")


def test_triangle_type():
    assert triangle_type(3, 3, 3) == "равносторонний"
    assert triangle_type(3, 3, 2) == "равнобедренный"
    assert triangle_type(3, 4, 5) == "разносторонний"
    with raises(ValueError):
        triangle_type(1, 2, 3)
    with raises(ValueError):
        triangle_type(-1, 2, 2)
    print("triangle_type tests passed")


def test_rle():
    data = b"ABBCCCDEF"
    encoded = encode_rle(data)
    assert decode_rle(encoded) == data
    for _ in range(200):
        n = random.randint(0, 200)
        data = bytes(random.randint(0, 3) for _ in range(n))
        assert decode_rle(encode_rle(data)) == data
    assert encode_rle(b"") == b""
    assert decode_rle(b"") == b""
    print("RLE tests passed")


def test_bank_account():
    acc = BankAccount("123", 100)
    acc.deposit(50)
    assert acc.balance == 150
    acc.withdraw(30)
    assert acc.balance == 120
    with raises(ValueError):
        acc.withdraw(1000)
    with raises(ValueError):
        acc.deposit(-1)
    with raises(ValueError):
        BankAccount("x", -10)
    print("BankAccount tests passed")


def test_raises():
    with raises(ZeroDivisionError):
        1 / 0
    try:
        with raises(ValueError):
            pass
        assert False, "should have raised"
    except AssertionError:
        pass
    print("raises tests passed")


if __name__ == "__main__":
    import doctest
    doctest.testmod(verbose=False)
    test_distance()
    test_bucketsort_random()
    test_binary_search()
    test_triangle_type()
    test_rle()
    test_bank_account()
    test_raises()
    print("All practice 5 tests passed.")

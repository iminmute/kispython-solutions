"""
Практическое занятие №4 — решения.
"""

from __future__ import annotations
import math


# =========================
# 1. Некоторые операции с классами и объектами
# =========================

def task_1_1(obj):
    """1.1 Вывести имена полей объекта, кроме служебных."""
    return [name for name in vars(obj) if not (name.startswith('__') and name.endswith('__'))]


def task_1_2(obj, method_name, *args, **kwargs):
    """1.2 Вызвать метод по имени, заданному строкой."""
    method = getattr(obj, method_name)
    return method(*args, **kwargs)


# 1.3 Проблема: MRO conflict. B наследуется от A, а C наследуется от A, B — 
# получается противоречивый порядок. Исправление:
class A:
    pass

class B(A):
    pass

class C(B):  # вместо class C(A, B)
    pass


def get_inheritance(cls):
    """1.4 Строка иерархии наследования."""
    return " -> ".join(c.__name__ for c in cls.mro())


# =========================
# 2. Хэш-таблица (своя реализация dict)
# =========================

class HashTable:
    """Простая хэш-таблица на списке пар ключ-значение (цепочки/линейный поиск)."""

    def __init__(self):
        self._buckets = [[] for _ in range(8)]
        self._size = 0

    def _bucket_index(self, key):
        return hash(key) % len(self._buckets)

    def _rehash(self):
        old = self._buckets
        self._buckets = [[] for _ in range(len(old) * 2)]
        self._size = 0
        for bucket in old:
            for k, v in bucket:
                self[k] = v

    def __setitem__(self, key, value):
        bucket = self._buckets[self._bucket_index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self._size > len(self._buckets) * 0.75:
            self._rehash()

    def __getitem__(self, key):
        bucket = self._buckets[self._bucket_index(key)]
        for k, v in bucket:
            if k == key:
                return v
        raise KeyError(key)

    def __contains__(self, key):
        bucket = self._buckets[self._bucket_index(key)]
        return any(k == key for k, _ in bucket)

    def __delitem__(self, key):
        bucket = self._buckets[self._bucket_index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                del bucket[i]
                self._size -= 1
                return
        raise KeyError(key)

    def __len__(self):
        return self._size

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    def keys(self):
        return [k for bucket in self._buckets for k, _ in bucket]

    def values(self):
        return [v for bucket in self._buckets for _, v in bucket]

    def items(self):
        return [(k, v) for bucket in self._buckets for k, v in bucket]

    def __iter__(self):
        # итератор по ключам (как dict)
        for bucket in self._buckets:
            for k, _ in bucket:
                yield k

    def __repr__(self):
        pairs = ", ".join(f"{k!r}: {v!r}" for k, v in self.items())
        return "{" + pairs + "}"


def test_hash_table():
    import random
    ht = HashTable()
    d = {}
    # случайные операции
    keys = [f"k{i}" for i in range(100)]
    for k in keys:
        v = random.randint(0, 1000)
        ht[k] = v
        d[k] = v
        assert ht[k] == d[k]
        assert len(ht) == len(d)

    # перезапись
    for k in keys[:20]:
        v = random.randint(1000, 2000)
        ht[k] = v
        d[k] = v
        assert ht[k] == d[k]

    # contains
    for k in keys:
        assert (k in ht) == (k in d)
    assert ("nope" in ht) == ("nope" in d)

    # удаление
    for k in keys[:10]:
        del ht[k]
        del d[k]
        assert len(ht) == len(d)

    # итерация
    assert sorted(list(ht)) == sorted(list(d.keys()))

    # get
    assert ht.get("nope", 42) == 42

    # вложенные циклы по итератору
    ht2 = HashTable()
    ht2["a"] = 1
    ht2["b"] = 2
    pairs = []
    for k1 in ht2:
        for k2 in ht2:
            pairs.append((k1, k2))
    assert len(pairs) == 4
    print("HashTable tests passed")


# 2.4 struct
def struct(*field_names):
    """Создаёт простой класс-структуру с __slots__."""
    name = "Struct(" + ",".join(field_names) + ")"

    def __init__(self, **kwargs):
        for f in field_names:
            setattr(self, f, kwargs.get(f))

    def __repr__(self):
        args = ",".join(f"{f}={getattr(self, f)!r}" for f in field_names)
        return f"Struct({args})"

    def __eq__(self, other):
        return type(self) is type(other) and all(getattr(self, f) == getattr(other, f) for f in field_names)

    return type(name, (), {"__slots__": field_names, "__init__": __init__, "__repr__": __repr__, "__eq__": __eq__})


# =========================
# 3. Деревья выражений
# =========================

class Num:
    def __init__(self, value):
        self.value = value


class Add:
    def __init__(self, left, right):
        self.left = left
        self.right = right


class Mul:
    def __init__(self, left, right):
        self.left = left
        self.right = right


# 3.2 PrintVisitor
class PrintVisitor:
    def visit(self, node):
        method_name = 'visit_' + type(node).__name__
        method = getattr(self, method_name)
        return method(node)

    def visit_Num(self, node):
        return str(node.value)

    def visit_Add(self, node):
        return f"({self.visit(node.left)} + {self.visit(node.right)})"

    def visit_Mul(self, node):
        return f"({self.visit(node.left)} * {self.visit(node.right)})"


# 3.3 CalcVisitor
class CalcVisitor:
    def visit(self, node):
        method_name = 'visit_' + type(node).__name__
        return getattr(self, method_name)(node)

    def visit_Num(self, node):
        return node.value

    def visit_Add(self, node):
        return self.visit(node.left) + self.visit(node.right)

    def visit_Mul(self, node):
        return self.visit(node.left) * self.visit(node.right)


# 3.4 StackVisitor
class StackVisitor:
    def visit(self, node):
        method_name = 'visit_' + type(node).__name__
        return getattr(self, method_name)(node)

    def visit_Num(self, node):
        return f"PUSH {node.value}"

    def visit_Add(self, node):
        return self.visit(node.left) + "\n" + self.visit(node.right) + "\nADD"

    def visit_Mul(self, node):
        return self.visit(node.left) + "\n" + self.visit(node.right) + "\nMUL"


# =========================
# 4. HTML DSL
# =========================

class HTML:
    def __init__(self):
        self._lines = []
        self._indent = 0

    def _open(self, tag):
        self._lines.append("  " * self._indent + f"<{tag}>")
        self._indent += 1

    def _close(self, tag):
        self._indent -= 1
        self._lines.append("  " * self._indent + f"</{tag}>")

    def get_code(self):
        return "\n".join(self._lines)

    def __getattr__(self, tag):
        # returns a context manager / callable for tag
        html = self

        class Tag:
            def __call__(self, text=None):
                if text is not None:
                    html._lines.append("  " * html._indent + f"<{tag}>{text}</{tag}>")
                    return None
                return self

            def __enter__(self):
                html._open(tag)
                return self

            def __exit__(self, exc_type, exc, tb):
                html._close(tag)
                return False

        return Tag()


if __name__ == "__main__":
    # 1.1 / 1.2
    class Demo:
        def __init__(self):
            self.x = 10
            self.name = "test"
        def hello(self):
            return "hi"
    d = Demo()
    print("1.1:", task_1_1(d))
    print("1.2:", task_1_2(d, "hello"))
    print("1.4:", get_inheritance(OSError))

    # 2
    test_hash_table()
    Point = struct('x', 'y')
    p = Point(x=1, y=2)
    print("2.4:", type(p), p)

    # 3
    ast = Add(Num(7), Mul(Num(3), Num(2)))
    pv = PrintVisitor()
    cv = CalcVisitor()
    sv = StackVisitor()
    print("3.2:", pv.visit(ast))
    print("3.3:", cv.visit(ast))
    print("3.4:")
    print(sv.visit(ast))

    # 4
    html = HTML()
    with html.body():
        with html.div():
            with html.div():
                html.p('Первая строка.')
                html.p('Вторая строка.')
            with html.div():
                html.p('Третья строка.')
    print("4.1:")
    print(html.get_code())

    print("Practice 4 basic checks done.")

"""
Практическое занятие №6 — решения.
"""

from __future__ import annotations
import random
import math
from dataclasses import dataclass
from typing import Any, Callable


# =========================
# 1. Вводные задачи
# =========================

def deriv(f, h=1e-5):
    """1.1 Приближённая производная."""
    def df(x):
        return (f(x + h) - f(x - h)) / (2 * h)
    return df


# 1.2 Именованный кортеж на ФВП (без классов/словарей/кортежей)
# Представление: функция-геттер, замкнутая на полях.
def make_named(fields):
    def constructor(**kwargs):
        def obj(field):
            return kwargs[field]
        obj._fields = fields
        obj._values = kwargs
        return obj
    return constructor


person = make_named(('name', 'age'))

def person(name=None, age=None):
    def obj(field):
        if field == 'name':
            return name
        if field == 'age':
            return age
        raise KeyError(field)
    return obj

def get(obj, field):
    return obj(field)

def replace(obj, field, value):
    data = {
        'name': get(obj, 'name'),
        'age': get(obj, 'age'),
    }
    data[field] = value
    return person(**data)


# 1.3 Рекурсивный факториал как выражение (Y-комбинатор-подобно)
fact = (lambda f: lambda n: 1 if n <= 1 else n * f(f)(n - 1))(lambda f: lambda n: 1 if n <= 1 else n * f(f)(n - 1))


# 1.4 Декоратор io
def io(*funcs):
    *in_funcs, out_func = funcs
    def decorator(fn):
        def wrapper():
            args = [f() for f in in_funcs]
            result = fn(*args)
            return out_func(result)
        return wrapper
    return decorator


# 1.5 Декоратор collect
def collect(cls):
    objects = []
    old_init = cls.__init__

    def new_init(self, *args, **kwargs):
        if old_init is not object.__init__:
            old_init(self, *args, **kwargs)
        objects.append(self)

    cls.__init__ = new_init
    cls.get_objects = staticmethod(lambda: list(objects))
    return cls


# =========================
# 2. Работа со списками в функциональном стиле
# =========================

def pair(head_val, tail_val):
    """2.1 Элемент списка (cons)."""
    return lambda sel: sel(head_val, tail_val)

def head(lst):
    return lst(lambda h, t: h)

def tail(lst):
    return lst(lambda h, t: t)

NIL = None

def is_empty(lst):
    return lst is NIL

def make_list(*args):
    """2.2"""
    res = NIL
    for v in reversed(args):
        res = pair(v, res)
    return res

def list_to_string(lst):
    """2.3"""
    items = []
    cur = lst
    while not is_empty(cur):
        items.append(str(head(cur)))
        cur = tail(cur)
    return "[" + ", ".join(items) + "]"

def list_range(low, high):
    """2.4"""
    if low > high:
        return NIL
    return pair(low, list_range(low + 1, high))

def foldl(func, lst, acc):
    """2.5"""
    cur = lst
    while not is_empty(cur):
        acc = func(acc, head(cur))
        cur = tail(cur)
    return acc

def list_sum(lst):
    return foldl(lambda a, x: a + x, lst, 0)

def fact_list(n):
    return foldl(lambda a, x: a * x, list_range(1, n), 1)

def list_to_py(lst):
    return foldl(lambda a, x: a + [x], lst, [])

def list_reverse(lst):
    return foldl(lambda acc, x: pair(x, acc), lst, NIL)

def foldr(func, lst, acc):
    """2.10"""
    if is_empty(lst):
        return acc
    return func(head(lst), foldr(func, tail(lst), acc))

def list_map(func, lst):
    return foldr(lambda x, acc: pair(func(x), acc), lst, NIL)

def list_filter(pred, lst):
    return foldr(lambda x, acc: pair(x, acc) if pred(x) else acc, lst, NIL)

def sum_odd_squares(lst):
    return list_sum(list_map(lambda x: x * x, list_filter(lambda x: x % 2 != 0, lst)))

def list_concat(lst1, lst2):
    return foldr(lambda x, acc: pair(x, acc), lst1, lst2)

def list_replace(lst, index, value):
    if is_empty(lst):
        return NIL
    if index == 0:
        return pair(value, tail(lst))
    return pair(head(lst), list_replace(tail(lst), index - 1, value))


# =========================
# 3. Деревья выражений (dataclasses + match/case)
# =========================

@dataclass
class Num:
    value: int | float

@dataclass
class Add:
    left: Any
    right: Any

@dataclass
class Mul:
    left: Any
    right: Any

Expr = Num | Add | Mul


def print_expr(expr: Expr) -> str:
    match expr:
        case Num(v):
            return str(v)
        case Add(l, r):
            return f"({print_expr(l)} + {print_expr(r)})"
        case Mul(l, r):
            return f"({print_expr(l)} * {print_expr(r)})"
        case _:
            raise TypeError(f"Unknown expr: {expr!r}")


def calc_expr(expr: Expr):
    match expr:
        case Num(v):
            return v
        case Add(l, r):
            return calc_expr(l) + calc_expr(r)
        case Mul(l, r):
            return calc_expr(l) * calc_expr(r)
        case _:
            raise TypeError(f"Unknown expr: {expr!r}")


def stack_expr(expr: Expr) -> str:
    match expr:
        case Num(v):
            return f"PUSH {v}"
        case Add(l, r):
            return stack_expr(l) + "\n" + stack_expr(r) + "\nADD"
        case Mul(l, r):
            return stack_expr(l) + "\n" + stack_expr(r) + "\nMUL"
        case _:
            raise TypeError(f"Unknown expr: {expr!r}")


def dot_expr(expr: Expr) -> str:
    lines = ["digraph G {"]
    counter = [0]

    def walk(node):
        nid = counter[0]
        counter[0] += 1
        match node:
            case Num(v):
                lines.append(f'n{nid} [label="{v}" shape=circle]')
            case Add(l, r):
                lines.append(f'n{nid} [label="+" shape=circle]')
                lid = walk(l)
                rid = walk(r)
                lines.append(f"n{lid} -> n{nid}")
                lines.append(f"n{rid} -> n{nid}")
            case Mul(l, r):
                lines.append(f'n{nid} [label="*" shape=circle]')
                lid = walk(l)
                rid = walk(r)
                lines.append(f"n{lid} -> n{nid}")
                lines.append(f"n{rid} -> n{nid}")
        return nid

    walk(expr)
    lines.append("}")
    return "\n".join(lines)


# =========================
# 4. Комбинаторы регулярных выражений
# =========================

def sym(ch):
    def parse(text, groups=None):
        if text and text[0] == ch:
            return (text[1:], groups)
        return None
    return parse


def seq(*parsers):
    def parse(text, groups=None):
        res = (text, groups)
        for p in parsers:
            res = p(res[0], res[1])
            if res is None:
                return None
        return res
    return parse


def range_of(a, b):
    def parse(text, groups=None):
        if text and a <= text[0] <= b:
            return (text[1:], groups)
        return None
    return parse


def alt(*parsers):
    def parse(text, groups=None):
        for p in parsers:
            res = p(text, groups)
            if res is not None:
                return res
        return None
    return parse


def group(parser):
    def parse(text, groups=None):
        if groups is None:
            groups = []
        start = text
        res = parser(text, groups)
        if res is None:
            return None
        rest, gr = res
        matched = start[:len(start) - len(rest)]
        return (rest, gr + [matched])
    return parse


def many(parser):
    def parse(text, groups=None):
        res = (text, groups)
        while True:
            nxt = parser(res[0], res[1])
            if nxt is None or nxt[0] == res[0]:
                return res
            res = nxt
        return res
    return parse


def findall(parser):
    def parse(text, groups=None):
        if groups is None:
            groups = []
        i = 0
        while i <= len(text):
            res = parser(text[i:], list(groups))
            if res is not None and res[0] != text[i:]:
                groups = res[1]
                text_after = res[0]
                # advance to position after match
                consumed = len(text[i:]) - len(text_after)
                i = i + consumed
                text = text[:i] + text_after
                # rebuild: easier approach
                # but we need to keep scanning
            else:
                # try skipping one char
                # easier: scan forward
                pass
            break
        # simpler implementation
        groups = [] if groups is None else groups
        i = 0
        while i < len(text):
            res = parser(text[i:], groups)
            if res is not None:
                consumed = len(text[i:]) - len(res[0])
                if consumed == 0:
                    i += 1
                else:
                    groups = res[1]
                    i += consumed
            else:
                i += 1
        return ("", groups)
    return parse


# =========================
# 5. Функциональный DSL запросов к БД
# =========================

import csv

def Scan(filename):
    with open(filename, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row

def Print(parent):
    for row in parent:
        print(row)

def Field(name):
    return lambda row: row[name]

def Value(x):
    return lambda row: x

def Eq(a, b):
    return lambda row: a(row) == b(row)

def Ne(a, b):
    return lambda row: a(row) != b(row)

def Filter(pred, parent):
    for row in parent:
        if pred(row):
            yield row

def Project(new_schema, parent_schema, parent):
    for row in parent:
        yield {new: row[old] for new, old in zip(new_schema, parent_schema)}

def Join(left, right):
    right_rows = list(right)
    for lrow in left:
        for rrow in right_rows:
            merged = dict(lrow)
            for k, v in rrow.items():
                if k not in merged:
                    merged[k] = v
            # join condition: common keys must match
            common = set(lrow.keys()) & set(rrow.keys())
            if all(lrow[k] == rrow[k] for k in common):
                yield merged


# =========================
# 6. Нормальные алгоритмы Маркова
# =========================

def markov(text, rules):
    """6.1 Интерпретатор нормальных алгоритмов Маркова (без завершающих правил)."""
    changed = True
    while changed:
        changed = False
        for left, right in rules:
            idx = text.find(left)
            if idx != -1:
                text = text[:idx] + right + text[idx + len(left):]
                changed = True
                break
    return text


# 6.2 Проверка чётности двоичного числа
PARITY_RULES = [
    ('parity(0)', 'even'),
    ('parity(1)', 'odd'),
    ('0even', 'even'),
    ('0odd', 'odd'),
    ('1even', 'odd'),
    ('1odd', 'even'),
    ('parity(', 'parity('),  # no-op placeholder not needed
]

# Более аккуратные правила:
PARITY_RULES = [
    ('parity(0)', 'even'),
    ('parity(1)', 'odd'),
    ('0)', ')0'),
    ('1)', ')1'),
    ('(0', '( '),
    ('(1', '( '),
    (' 0', '0 '),
    (' 1', '1 '),
    ('( )', '('),
    ('(0', 'even('),
    ('(1', 'odd('),
    ('even(0', 'even('),
    ('even(1', 'odd('),
    ('odd(0', 'odd('),
    ('odd(1', 'even('),
    ('even(', 'even'),
    ('odd(', 'odd'),
    (' ', ''),
]


# =========================
# Тесты
# =========================

def test_all():
    # 1.1
    d = deriv(lambda x: x ** 3)
    assert abs(d(5) - 75) < 0.01

    # 1.2
    p1 = person(name='Иван', age=20)
    p2 = replace(replace(p1, 'name', 'Алексей'), 'age', 21)
    assert get(p1, 'name') == 'Иван'
    assert get(p1, 'age') == 20
    assert get(p2, 'name') == 'Алексей'
    assert get(p2, 'age') == 21

    # 1.3
    assert fact(5) == 120
    assert fact(0) == 1

    # 1.5
    @collect
    class C1:
        pass
    a = C1(); b = C1(); c = C1()
    assert len(C1.get_objects()) == 3

    # 2
    lst = make_list(1, 2, 3, 4, 5)
    assert list_to_py(lst) == [1, 2, 3, 4, 5]
    assert list_sum(make_list(1, 2, 3)) == 6
    assert fact_list(5) == 120
    assert list_to_py(list_reverse(make_list(1, 2, 3))) == [3, 2, 1]
    assert list_to_py(list_map(lambda x: x * 2, make_list(1, 2, 3))) == [2, 4, 6]
    assert list_to_py(list_filter(lambda x: x % 2 == 0, make_list(1, 2, 3, 4))) == [2, 4]
    assert sum_odd_squares(make_list(1, 2, 3, 4, 5)) == 35
    assert list_to_py(list_concat(make_list(1, 2), make_list(3, 4))) == [1, 2, 3, 4]
    assert list_to_py(list_replace(make_list(1, 2, 3), 1, 99)) == [1, 99, 3]

    # 3
    expr = Add(Num(7), Mul(Num(3), Num(2)))
    assert print_expr(expr) == "(7 + (3 * 2))"
    assert calc_expr(expr) == 13
    assert stack_expr(expr) == "PUSH 7\nPUSH 3\nPUSH 2\nMUL\nADD"
    dot = dot_expr(expr)
    assert "digraph G" in dot

    # 4
    re1 = seq(sym('a'), sym('b'), sym('c'))
    re2 = seq(sym('a'), sym('z'), sym('c'))
    assert re1('abc') is not None
    assert re2('abc') is None

    digit = range_of('0', '9')
    number = seq(digit, digit)
    assert number('42') is not None
    assert number('ab') is None

    hex_digit = alt(digit, range_of('a', 'f'), range_of('A', 'F'))
    hex_color = seq(sym('#'), hex_digit, hex_digit, hex_digit, hex_digit, hex_digit, hex_digit)
    assert hex_color('#ffaa43') is not None
    assert hex_color('#xxxxxx') is None

    # 6.1 Markov
    rules = [('|0', '0||'), ('1', '0|'), ('0', '')]
    assert markov('101', rules) == '|||||'

    print("All practice 6 tests passed.")


if __name__ == "__main__":
    test_all()

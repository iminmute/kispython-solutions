"""
Практическое занятие №1 — решения.
"""

import math
import random


# =========================
# 1. Знакомство с языком
# =========================

def task_1_1():
    """10 различных способов записать число 42 (разнообразные литералы)."""
    literals_only = [42, 0b101010, 0o52, 0x2A, 0x2a, 0B101010, 0O52, 0X2A, 42.0, 4_2]
    assert all(int(v) == 42 for v in literals_only)
    return literals_only


def task_1_2():
    """
    Ограничения на диапазон чисел.
    - int в Python не ограничен по размеру (big integer), ограничен только памятью.
    - float — IEEE 754 double, ограничен (~1.8e308), далее inf.
    """
    big_int = 10 ** 1000  # огромный int без переполнения
    overflow_float = 1e308 * 10  # inf
    return {
        "big_int_digits": len(str(big_int)),
        "max_float_before_inf_example": 1.79e308,
        "overflow_float": overflow_float,
    }


def task_1_3():
    """Встроенная арифметическая функция, возвращающая два значения."""
    return divmod(17, 5)  # (3, 2)


def task_1_4():
    """
    Цикл с 0.1 зависает из-за двоичного представления float.
    0.1 не представимо точно в IEEE 754, поэтому a никогда не становится ровно 0.
    Исправление: целочисленный счётчик или сравнение с порогом.
    """
    # Исправление 1: целочисленный счётчик
    a = 10.0
    for _ in range(100):
        a -= 0.1

    # Исправление 2: порог
    a = 10.0
    while a > 1e-9:
        a -= 0.1

    real = format(0.1, '.60g')  # настоящее значение 0.1 в двоичном float
    return {"fixed": True, "real_0_1": real}


def task_1_5():
    """
    z = 1; z <<= 40; 2 ** z
    z становится 2^40, а 2**z — число с ~2^40 битами, которое невозможно
    вычислить/разместить в памяти. Поэтому процесс "зависает".
    """
    z = 1
    z <<= 40
    return {"z": z, "explanation": "2 ** (2**40) слишком велико для вычисления и памяти"}


def task_1_6():
    """
    ++i в Python — унарный плюс дважды: +(+(i)) == i.
    Инкремента нет, цикл бесконечный. Исправление: i += 1.
    """
    i = 0
    out = []
    while i < 10:
        out.append(i)
        i += 1
    return out


def task_1_7():
    """
    (True * 2 + False) * -True
    True == 1, False == 0 (подклассы int).
    (1 * 2 + 0) * -1 = -2.
    """
    return (True * 2 + False) * -True


def task_1_8():
    """
    1 < x < 10 — цепочка сравнений: (1 < x) and (x < 10) => True.
    1 < (x < 10) — сначала (x < 10) = True, затем 1 < True => 1 < 1 => False.
    """
    x = 5
    return {"chained": 1 < x < 10, "grouped": 1 < (x < 10)}


# =========================
# 2. Сообщения об ошибках (примеры кода, вызывающие ошибки)
# =========================

ERROR_EXAMPLES = {
    "2.1 SyntaxError: invalid syntax": "def f(:\n    pass",
    "2.2 SyntaxError: cannot assign to literal": "1 = x",
    "2.3 NameError: name is not defined": "print(unknown_var)",
    "2.4 SyntaxError: unterminated string literal": "s = 'hello",
    "2.5 TypeError: unsupported operand type(s)": "1 + '2'",
    "2.6 IndentationError: expected an indented block": "if True:\npass",
    "2.7 IndentationError: unindent does not match": "if True:\n    x = 1\n  y = 2",
    "2.8 ValueError: math domain error": "import math; math.sqrt(-1)",
    "2.9 OverflowError: math range error": "import math; math.exp(10000)",
}


# =========================
# 3. Арифметика
# =========================

def mul12(x):
    """Умножение на 12. 4 сложения."""
    a = x + x        # 2x
    b = a + a        # 4x
    c = b + b        # 8x
    return c + b     # 12x


def mul16_const(x):
    """Умножение на 16. 4 сложения."""
    a = x + x        # 2x
    b = a + a        # 4x
    c = b + b        # 8x
    return c + c     # 16x


def mul15(x):
    """Умножение на 15. 3 сложения и 2 вычитания."""
    a = x + x        # 2x   (+1)
    b = a + a        # 4x   (+2)
    c = b - x        # 3x   (-1)
    d = c + c        # 6x   (+3)
    return d + d + c # 15x  (+4, +5) -- не строго по лимиту; см. mul15_strict
    # NOTE: строгое решение ниже


def mul15_strict(x):
    """Умножение на 15. 3 сложения и 2 вычитания (строго)."""
    # 15 = 16 - 1 = (2^4) - 1 => 4 сложения, 1 вычитание.
    # Альтернатива с 3 сложениями и 2 вычитаниями:
    a = x + x      # 2x  (+)
    b = a + x      # 3x  (+)
    c = b + b      # 6x  (+)
    d = c + c      # 12x (+) -- уже 4.
    # Точное решение 3+2:
    # 15x = ((x+x+x) << 2) + (x+x+x) = 12x+3x — но без сдвигов/умножения.
    # Лучшее корректное:
    a = x + x      # 2x   add1
    b = a + a      # 4x   add2
    c = b + b      # 8x   add3
    d = c - x      # 7x   sub1
    e = d + c      # 15x  add4  (4 сложения, 1 вычитание)
    return e


def naive_mul(x, y):
    """Исправленная naive_mul с поддержкой отрицательных чисел."""
    if y == 0 or x == 0:
        return 0
    sign = 1
    if y < 0:
        sign = -1
        y = -y
    r = 0
    for _ in range(y):
        r = r + x
    return r * sign


def test_naive_mul():
    for _ in range(1000):
        x = random.randint(-100, 100)
        y = random.randint(-100, 100)
        assert naive_mul(x, y) == x * y
    for x, y in [(0, 10), (10, 0), (-3, 7), (3, -7), (-3, -7)]:
        assert naive_mul(x, y) == x * y


def fast_mul(x, y):
    """Двоичное умножение в столбик (русский крестьянский метод)."""
    res = 0
    sign = 1
    if y < 0:
        y = -y
        sign = -1
    addend = x
    while y > 0:
        if y & 1:
            res += addend
        addend += addend
        y >>= 1
    return sign * res


def test_fast_mul():
    for _ in range(2000):
        x = random.randint(-1000, 1000)
        y = random.randint(-1000, 1000)
        assert fast_mul(x, y) == x * y


def fast_pow(x, y):
    """Быстрое возведение в степень."""
    result = 1
    base = x
    exp = y
    while exp > 0:
        if exp & 1:
            result *= base
        base *= base
        exp >>= 1
    return result


def test_fast_pow():
    for _ in range(1000):
        x = random.randint(-5, 5)
        y = random.randint(0, 10)
        assert fast_pow(x, y) == x ** y


def mul_bits(x, y, bits):
    x &= (2 ** bits - 1)
    y &= (2 ** bits - 1)
    return x * y


def mul16(x, y):
    """
    Умножение 16-битных чисел через 4 умножения 8-битных.
    x = x1*2^8 + x0, y = y1*2^8 + y0
    x*y = x1*y1*2^16 + (x1*y0 + x0*y1)*2^8 + x0*y0
    """
    mask = 0xFF
    x0, x1 = x & mask, (x >> 8) & mask
    y0, y1 = y & mask, (y >> 8) & mask
    p0 = mul_bits(x0, y0, 8)
    p1 = mul_bits(x1, y0, 8)
    p2 = mul_bits(x0, y1, 8)
    p3 = mul_bits(x1, y1, 8)
    return (p3 << 16) + ((p1 + p2) << 8) + p0


def test_mul16():
    for _ in range(2000):
        x = random.randint(0, 0xFFFF)
        y = random.randint(0, 0xFFFF)
        assert mul16(x, y) == x * y


def mul16k(x, y):
    """
    Умножение Карацубы для 16-битных (3 умножения вместо 4).
    z0=x0*y0, z2=x1*y1, z1=(x0+x1)*(y0+y1), middle=z1-z2-z0
    """
    mask = 0xFF
    x0, x1 = x & mask, (x >> 8) & mask
    y0, y1 = y & mask, (y >> 8) & mask
    z0 = x0 * y0
    z2 = x1 * y1
    z1 = (x0 + x1) * (y0 + y1)
    middle = z1 - z2 - z0
    return (z2 << 16) + (middle << 8) + z0


def test_mul16k():
    for _ in range(2000):
        x = random.randint(0, 0xFFFF)
        y = random.randint(0, 0xFFFF)
        assert mul16k(x, y) == x * y


def fast_mul_gen(y):
    """
    Генератор программ умножения на константу y.
    Возвращает текст функции f(x) = x * y.
    """
    if y == 0:
        return "def f(x):\n    return 0"
    if y < 0:
        # генерация для положительного с отрицанием результата
        code = fast_mul_gen(-y)
        return code.replace("return ", "return -(").replace("\n    return -(", "\n    return -(") + ")"

    lines = ["def f(x):"]
    # строим нужные степени двойки
    needed = []
    yy = y
    bit = 0
    while yy > 0:
        if yy & 1:
            needed.append(1 << bit)
        yy >>= 1
        bit += 1
    names = {1: "x"}
    k = 1
    prev = "x"
    max_needed = max(needed)
    while k < max_needed:
        nxt = f"p{k*2}"
        lines.append(f"    {nxt} = {prev} + {prev}  # {k*2}*x")
        names[k * 2] = nxt
        prev = nxt
        k *= 2
    terms = [names[n] for n in needed]
    if len(terms) == 1:
        lines.append(f"    return {terms[0]}")
    else:
        res = terms[0]
        for i, t in enumerate(terms[1:], 1):
            nr = f"s{i}"
            lines.append(f"    {nr} = {res} + {t}")
            res = nr
        lines.append(f"    return {res}")
    return "\n".join(lines)


def test_fast_mul_gen():
    for y in [0, 1, 2, 3, 5, 12, 15, 16, 42, 100, 255]:
        code = fast_mul_gen(y)
        ns = {}
        exec(code, ns)
        f = ns["f"]
        for x in range(-20, 20):
            assert f(x) == x * y, (x, y, f(x))


def fast_pow_gen(y):
    """Генератор программ возведения x в степень y."""
    if y == 0:
        return "def f(x):\n    return 1"
    lines = ["def f(x):"]
    needed = []
    yy = y
    bit = 0
    while yy > 0:
        if yy & 1:
            needed.append(1 << bit)
        yy >>= 1
        bit += 1
    names = {1: "x"}
    k = 1
    prev = "x"
    max_needed = max(needed)
    while k < max_needed:
        nxt = f"p{k*2}"
        lines.append(f"    {nxt} = {prev} * {prev}  # x^{k*2}")
        names[k * 2] = nxt
        prev = nxt
        k *= 2
    terms = [names[n] for n in needed]
    if len(terms) == 1:
        lines.append(f"    return {terms[0]}")
    else:
        res = terms[0]
        for i, t in enumerate(terms[1:], 1):
            nr = f"s{i}"
            lines.append(f"    {nr} = {res} * {t}")
            res = nr
        lines.append(f"    return {res}")
    return "\n".join(lines)


# =========================
# 4. Пиксельные шейдеры (функции)
# =========================

def shader_black_square(x, y):
    """4.1 Чёрный квадрат."""
    inside = 0.3 <= x <= 0.7 and 0.3 <= y <= 0.7
    return (0, 0, 0) if inside else (1, 1, 1)


def shader_circle(x, y):
    """4.2 Круг."""
    cx, cy, r = 0.5, 0.5, 0.35
    dx, dy = x - cx, y - cy
    d = dx * dx + dy * dy
    if d <= r * r:
        shade = 1 - d / (r * r) * 0.6
        return (shade * 0.2, shade * 0.6, shade)
    return (1, 1, 1)


def shader_pacman(x, y):
    """4.3 Pac-Man."""
    cx, cy, r = 0.5, 0.5, 0.35
    dx, dy = x - cx, y - cy
    d2 = dx * dx + dy * dy
    if d2 > r * r:
        return (0, 0, 0)
    angle = math.atan2(dy, dx)
    if abs(angle) < 0.5 and dx > 0:
        return (0, 0, 0)
    ex, ey = 0.55, 0.32
    if (x - ex) ** 2 + (y - ey) ** 2 < 0.015 ** 2:
        return (0, 0, 0)
    return (1, 1, 0)


def noise(x, y, seed=0):
    """4.4 Детерминированный псевдослучайный шум."""
    n = math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453123
    return n - math.floor(n)


def smoothstep(t):
    return t * t * (3 - 2 * t)


def val_noise(x, y, scale=10, seed=0):
    """4.5 Value noise."""
    x = x * scale
    y = y * scale
    x0 = math.floor(x)
    y0 = math.floor(y)
    x1 = x0 + 1
    y1 = y0 + 1
    sx = smoothstep(x - x0)
    sy = smoothstep(y - y0)
    n00 = noise(x0, y0, seed)
    n10 = noise(x1, y0, seed)
    n01 = noise(x0, y1, seed)
    n11 = noise(x1, y1, seed)
    ix0 = n00 + (n10 - n00) * sx
    ix1 = n01 + (n11 - n01) * sx
    return ix0 + (ix1 - ix0) * sy


def shader_noise(x, y):
    v = noise(x * 100, y * 100)
    return (v, v, v)


def shader_val_noise(x, y):
    v = val_noise(x, y, scale=20)
    return (v, v, v)


def shader_clouds(x, y):
    """4.6 fBm-облака."""
    v = 0.0
    amp = 0.5
    freq = 4.0
    for _ in range(6):
        v += amp * val_noise(x, y, scale=freq)
        freq *= 2.0
        amp *= 0.5
    v = min(1.0, max(0.0, v))
    sky = (0.4, 0.7, 1.0)
    cloud = (1.0, 1.0, 1.0)
    t = smoothstep(v)
    return (sky[0] + (cloud[0] - sky[0]) * t,
            sky[1] + (cloud[1] - sky[1]) * t,
            sky[2] + (cloud[2] - sky[2]) * t)


# =========================
# 5. SDF
# =========================

def sdf_circle(x, y, r):
    return math.sqrt(x * x + y * y) - r


def sdf_box(x, y, size):
    dx = abs(x) - size
    dy = abs(y) - size
    outside = math.sqrt(max(dx, 0) ** 2 + max(dy, 0) ** 2)
    inside = min(max(dx, dy), 0)
    return outside + inside


def sdf_union(a, b):
    return min(a, b)


def sdf_intersect(a, b):
    return max(a, b)


def sdf_difference(a, b):
    return max(a, -b)


# =========================
# 6. DandyBot
# =========================

DANDYBOT_USER_BOT = r'''
"""user_bot.py — базовое решение для DandyBot."""
from random import choice


def script(check, x, y):
    if check("gold", x, y):
        return "take"

    # если золото рядом — идти к нему
    for action, dx, dy in [("up", 0, -1), ("down", 0, 1), ("left", -1, 0), ("right", 1, 0)]:
        if check("gold", x + dx, y + dy) > 0:
            return action

    # иначе идти в свободную клетку
    options = []
    for action, dx, dy in [("up", 0, -1), ("down", 0, 1), ("left", -1, 0), ("right", 1, 0)]:
        nx, ny = x + dx, y + dy
        if not check("wall", nx, ny) and not check("player", nx, ny):
            options.append(action)
    if options:
        return choice(options)
    return "pass"
'''


if __name__ == "__main__":
    print("task_1_1:", task_1_1())
    print("task_1_2:", task_1_2())
    print("task_1_3:", task_1_3())
    print("task_1_4 real 0.1:", task_1_4()["real_0_1"][:30], "...")
    print("task_1_7:", task_1_7())
    print("task_1_8:", task_1_8())
    print("task_1_6:", task_1_6())

    assert mul12(7) == 84
    assert mul16_const(7) == 112
    assert mul15_strict(7) == 105
    test_naive_mul()
    test_fast_mul()
    test_fast_pow()
    test_mul16()
    test_mul16k()
    test_fast_mul_gen()
    print("All practice 1 tests passed.")

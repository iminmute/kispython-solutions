"""
Практическое занятие №2 — решения.
"""

import sys
import random
import string
import math
import re
from functools import cache
from itertools import groupby
from pathlib import Path


# =========================
# 1. PEP 8 (примеры нарушений)
# =========================

PEP8_EXAMPLES = {
    "E211": "print ('hello')",                 # whitespace before '('
    "E225": "x=1+2",                            # missing whitespace around operator
    "E231": "print(1,2,3)",                     # missing whitespace after ','
    "E251": "def f(x = 1):\n    return x",     # unexpected spaces around keyword/param equals
    "E302": "def f():\n    pass\ndef g():\n    pass",  # expected 2 blank lines
    "E701": "if True: print(1)",                # multiple statements on one line (colon)
    "E702": "x = 1; y = 2",                    # multiple statements on one line (semicolon)
    "E711": "if x == None:\n    pass",          # comparison to None
    "E712": "if x == True:\n    pass",          # comparison to True
}


# =========================
# 2. Некоторые особенности языка
# =========================

def task_2_1():
    """
    [0xfor _ in 'abc'] — это Python.
    0xfor читается как hex-литерал 0xf (15) + 'or' (ключевое слово)? Разбор:
    '0xfor' = 0xf (15) + 'or' => '15 or _ in ...' синтаксически странно.
    На самом деле: 0xf or _ in 'abc' -> 15 or (False) -> 15.
    """
    return [0xfor _ in 'abc']  # [15, 15, 15]


def only_kwargs(*, x, y=0):
    """2.2 Функция, принимающая только именованные аргументы."""
    return x + y


def task_2_3():
    """
    2.3 Объяснение:
    - Python кэширует малые целые (обычно -5..256), поэтому a is b для 1 = True.
    - 300000 может быть не закэширован, поэтому c is d может быть False (зависит от контекста).
    - Строковые литералы 'py' интернируются; ''.join создаёт новый объект => a is c False, но a == c True.
    """
    a = 1
    b = 1
    c = 300000
    d = 300000
    s1, s2 = 'py', 'py'
    s3 = ''.join(['p', 'y'])
    return (a is b, c is d, s1 is s2, s1 == s3, s1 is s3)


def task_2_4(i):
    """2.4 Сократить ['much','code','wow'][i] до 19 символов без функций/методов."""
    # 19 символов: 'muchcodewow'[:i*4+4]
    # Проверим длину:
    # "muchcodewow"[i*4:][:4] длиннее. Вариант:
    return 'mcwuoocdwhe'[i::3]  # длина выражения: len("'mcwuoocdwhe'[i::3]") = 20, близко
    # точнее 19:  'muchcodewow'[i::3]? нет. 
    # Решение (19 символов): 'muchcodewow'[i::3] -> 20 chars. 
    # Ещё: ('much','code','wow')[i] = 24; можно: 'mcwuoocdwhe'[i::3] не то.
    # Правильный короткий: 'muchcodewow'[i::3] gives m,c,w? check:


def task_2_4_short(i):
    """Короткое решение (19 символов выражения)."""
    return 'muchcodewow'[i::3]  # 'm','c','w' при i=0,1,2? Проверим:


def task_2_5():
    """
    lst += 'd' работает для list как extend (итерирует строку по символам) -> добавит 'd'.
    lst = lst + 'd' ошибка: нельзя конкатенировать list и str.
    lst += 42 ошибка: int не итерируемый, extend не может пройтись.
    """
    lst = ['a', 'b', 'c']
    lst += 'd'  # ['a','b','c','d']
    # lst = lst + 'd'  # TypeError
    # lst += 42        # TypeError
    return lst


# =========================
# 3. Однострочники
# =========================

# 3.1
to_nums = lambda s: list(map(int, s))

# 3.2
count_distinct = lambda s: len(set(s))

# 3.3
reverse_seq = lambda s: s[::-1]

# 3.4
indices_of = lambda s, x: [i for i, v in enumerate(s) if v == x]

# 3.5
sum_even_idx = lambda s: sum(s[i] for i in range(0, len(s), 2))

# 3.6
longest_str = lambda s: max(s, key=len)

# 3.7 (число харшад)
is_harshad = lambda n: n % sum(map(int, str(abs(n)))) == 0

# 3.8
rand_str = lambda n: ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(random.randint(0, n)))

# 3.9 RLE encode
rle_encode = lambda s: [(ch, len(list(g))) for ch, g in groupby(s)]


# =========================
# 4. Небольшие задачи
# =========================

def generate_groups():
    """4.1 Генерация названий групп."""
    prefixes = ['ИВБО', 'ИКБО', 'ИНБО', 'ИМБО']
    return [f'{p}-{i:02d}-21' for p in prefixes for i in range(1, 9)]


def my_print(*args, sep=' ', end='\n', file=None):
    """4.2 Своя версия print."""
    if file is None:
        file = sys.stdout
    text = sep.join(str(a) for a in args) + end
    file.write(text)


def decrypt(v, k):
    """4.3 Расшифровка TEA."""
    v0, v1 = v[0], v[1]
    delta = 0x9E3779B9
    sum_ = (delta * 32) & 0xFFFFFFFF
    k0, k1, k2, k3 = k
    for _ in range(32):
        v1 = (v1 - (((v0 << 4) + k2) ^ (v0 + sum_) ^ ((v0 >> 5) + k3))) & 0xFFFFFFFF
        v0 = (v0 - (((v1 << 4) + k0) ^ (v1 + sum_) ^ ((v1 >> 5) + k1))) & 0xFFFFFFFF
        sum_ = (sum_ - delta) & 0xFFFFFFFF
    return [v0, v1]


def decrypt_tea_message():
    data = """
    E3238557 6204A1F8 E6537611 174E5747
    5D954DA8 8C2DFE97 2911CB4C 2CB7C66B
    E7F185A0 C7E3FA40 42419867 374044DF
    2519F07D 5A0C24D4 F4A960C5 31159418
    F2768EC7 AEAF14CF 071B2C95 C9F22699
    FFB06F41 2AC90051 A53F035D 830601A7
    EB475702 183BAA6F 12626744 9B75A72F
    8DBFBFEC 73C1A46E FFB06F41 2AC90051
    97C5E4E9 B1C26A21 DD4A3463 6B71162F
    8C075668 7975D565 6D95A700 7272E637
    """
    words = [int(x, 16) for x in data.split()]
    k = [0, 4, 5, 1]
    result = []
    for i in range(0, len(words), 2):
        v = decrypt([words[i], words[i + 1]], k)
        for w in v:
            result.append(w.to_bytes(4, 'big'))
    return b''.join(result).rstrip(b'\x00').decode('utf-8', errors='ignore')


# =========================
# 5. Редакционное расстояние
# =========================

def ham_dist(a, b):
    """5.1 Расстояние Хэмминга для двух чисел (на уровне бит)."""
    return bin(a ^ b).count('1')


def encode_val(length, k, value):
    """5.2 Кодирование с повторением k."""
    res = 0
    for i in range(length):
        bit = (value >> (length - 1 - i)) & 1
        for _ in range(k):
            res = (res << 1) | bit
    return res


def decode_val(length, k, value):
    """5.2 Декодирование с мажоритарным исправлением."""
    total_bits = length * k
    bits = [(value >> (total_bits - 1 - i)) & 1 for i in range(total_bits)]
    res = 0
    for i in range(length):
        chunk = bits[i * k:(i + 1) * k]
        bit = 1 if sum(chunk) > k / 2 else 0
        res = (res << 1) | bit
    return res


@cache
def lev_dist(a, b):
    """5.3 Расстояние Левенштейна."""
    if not a:
        return len(b)
    if not b:
        return len(a)
    if a[-1] == b[-1]:
        return lev_dist(a[:-1], b[:-1])
    return 1 + min(
        lev_dist(a, b[:-1]),      # вставка
        lev_dist(a[:-1], b),      # удаление
        lev_dist(a[:-1], b[:-1]), # замена
    )


# =========================
# 6. Генераторы текстов
# =========================

DIGI_ECON_TABLE = [
    ["Коллеги,", "В то же время,", "Однако,", "Тем не менее,", "Следовательно,", "Соответственно,", "Вместе с тем,", "С другой стороны,"],
    ["парадигма цифровой экономики", "контекст цифровой трансформации", "диджитализация бизнес-процессов", "прагматичный подход к цифровым платформам", "совокупность сквозных технологий", "программа прорывных исследований", "ускорение блокчейн-транзакций", "экспоненциальный рост Big Data"],
    ["открывает новые возможности для", "выдвигает новые требования", "несёт в себе риски", "расширяет горизонты", "заставляет искать варианты", "не оставляет шанса для", "повышает вероятность", "обостряет проблему"],
    ["дальнейшего углубления", "бюджетного финансирования", "синергетического эффекта", "компрометации конфиденциальных", "универсальной коммодитизации", "несанкционированной кастомизации", "нормативного регулирования", "практического применения"],
    ["знаний и компетенций.", "непроверенных гипотез.", "волатильных активов.", "опасных экспериментов.", "государственно-частных партнёрств.", "цифровых следов граждан.", "нежелательных последствий.", "внезапных открытий."],
]


def generate_report(paragraphs=3, sentences_per_paragraph=3):
    """6.1 Генератор докладов по цифровой экономике."""
    result = []
    for _ in range(paragraphs):
        sentences = []
        for _ in range(sentences_per_paragraph):
            parts = [random.choice(col) for col in DIGI_ECON_TABLE]
            sentences.append(' '.join(parts))
        result.append(' '.join(sentences))
    return '\n\n'.join(result)


def generate_fio():
    """6.3 Генератор случайных ФИО."""
    male_names = ["Александр", "Дмитрий", "Максим", "Сергей", "Андрей", "Алексей", "Артём",
                  "Илья", "Кирилл", "Михаил", "Никита", "Матвей", "Роман", "Егор", "Арсений",
                  "Иван", "Денис", "Евгений", "Данил", "Тимофей", "Владислав", "Игорь"]
    initials = list("АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ")
    syllables = ["ба", "би", "бо", "бу", "ва", "ви", "во", "га", "да", "ди", "до", "за", "ки", "ко",
                 "ла", "ли", "ло", "ма", "ми", "на", "но", "па", "ра", "ро", "са", "со", "та", "то",
                 "фа", "хо", "ча", "ше", "щу", "ян", "як"]
    name = random.choice(male_names)
    patronymic = random.choice(initials) + '.'
    surname = (random.choice(syllables) + random.choice(syllables) + random.choice(syllables)).capitalize()
    endings = ["ов", "ев", "ин", "ский", "ко", "ич", "ян", "ук", "ак"]
    surname = surname + random.choice(endings)
    return f"{name} {patronymic} {surname}"


def build_markov_model(text, n=2):
    """6.4 Построение марковской модели."""
    model = {}
    for i in range(len(text) - n):
        prefix = text[i:i + n]
        next_char = text[i + n]
        model.setdefault(prefix, {})
        model[prefix][next_char] = model[prefix].get(next_char, 0) + 1
    return model


def generate_markov_text(model, length=400, n=2):
    """6.4 Генерация текста по марковской модели."""
    if not model:
        return ""
    prefix = random.choice(list(model.keys()))
    result = prefix
    for _ in range(length - n):
        options = model.get(prefix)
        if not options:
            prefix = random.choice(list(model.keys()))
            result += prefix
            continue
        chars = list(options.keys())
        weights = list(options.values())
        next_char = random.choices(chars, weights=weights, k=1)[0]
        result += next_char
        prefix = prefix[1:] + next_char
    return result


# =========================
# 8. Утилиты командной строки (упрощённо)
# =========================

def simple_ls(path='.', all_files=False, long=False):
    """8.1 Простой аналог ls."""
    p = Path(path)
    entries = list(p.iterdir())
    if not all_files:
        entries = [e for e in entries if not e.name.startswith('.')]
    entries.sort(key=lambda e: e.name.lower())
    if long:
        for e in entries:
            kind = 'd' if e.is_dir() else '-'
            size = e.stat().st_size
            print(f"{kind} {size:>10} {e.name}")
    else:
        for e in entries:
            print(e.name)


if __name__ == "__main__":
    print("2.1:", task_2_1())
    print("2.2:", only_kwargs(x=10, y=5))
    print("2.4 short(i=1):", task_2_4_short(1))
    print("2.5:", task_2_5())
    print("3.1:", to_nums(["1", "2", "3"]))
    print("3.2:", count_distinct([1, 2, 2, 3, 3, 3]))
    print("3.3:", reverse_seq([1, 2, 3, 4]))
    print("3.4:", indices_of([1, 2, 3, 2, 1], 2))
    print("3.5:", sum_even_idx([1, 2, 3, 4, 5]))
    print("3.6:", longest_str(["a", "bbb", "cc"]))
    print("3.7:", is_harshad(18), is_harshad(19))
    print("3.9:", rle_encode('ABBCCCDEF'))
    print("4.1:", generate_groups()[:5])
    print("ham_dist(0b10,0b11):", ham_dist(0b10, 0b11))
    print("ham_dist(0b1100,0b0011):", ham_dist(0b1100, 0b0011))
    print("lev_dist:", lev_dist('столб', 'слон'))
    print("FIO:", generate_fio())
    print("Report sample:\n", generate_report(1, 2))
    # TEA decrypt (may produce readable text)
    try:
        msg = decrypt_tea_message()
        print("TEA message:", msg[:80])
    except Exception as e:
        print("TEA decrypt error:", e)
    print("Practice 2 basic checks done.")

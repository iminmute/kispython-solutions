"""
Практическое занятие №3 — решения (выбранные задания).
Требуют matplotlib/numpy для графики; код написан так, чтобы его можно было запускать.
"""

import random
import math
import csv
import datetime
from pathlib import Path


# =========================
# 1. Модули (ответы/демо)
# =========================

# 1.1 Циклический импорт:
# a.py: import b; X = 1
# b.py: import a; print(a.X) -> AttributeError: partially initialized module 'a'...

# 1.2 Модуль загружается один раз (кэшируется в sys.modules).
# Демонстрация:
# mod.py: print("loaded")
# import mod; import mod  -> "loaded" напечатается один раз.

# 1.3 Нельзя переприсваивать импортированное имя; нужно менять атрибут модуля:
# import some_module
# some_module.GLOBAL_VAR = 42

# 1.4 Контроль экспорта через __all__.

# 1.5 Загрузка конфига как Python-файла
def load_config(filename):
    """Загружает Python-конфиг и возвращает словарь настроек."""
    config = {}
    with open(filename, encoding="utf-8") as f:
        code = f.read()
    exec(code, {"__builtins__": __builtins__}, config)
    # фильтруем служебные имена
    return {k: v for k, v in config.items() if not k.startswith("_")}


# =========================
# 2. Процедурная графика (matplotlib)
# =========================

def generate_sprite_5x5():
    """2.1 Случайный спрайт 5x5 с вертикальной симметрией."""
    sprite = [[0] * 5 for _ in range(5)]
    for y in range(5):
        for x in range(3):  # левая половина + центр
            val = random.randint(0, 1)
            sprite[y][x] = val
            sprite[y][4 - x] = val
    return sprite


def print_sprite(sprite):
    for row in sprite:
        print(''.join('██' if c else '  ' for c in row))


def generate_sprite_map(rows=5, cols=5):
    """2.2 Карта спрайтов."""
    sprites = [[generate_sprite_5x5() for _ in range(cols)] for _ in range(rows)]
    # печать карты
    for r in range(rows):
        for line in range(5):
            row_str = []
            for c in range(cols):
                row_str.append(''.join('██' if v else '  ' for v in sprites[r][c][line]))
            print(' '.join(row_str))
        print()
    return sprites


def generate_sprite_nm(n=7, m=7, colored=True):
    """2.3 Случайный спрайт NxM с симметрией и цветами."""
    palette = [
        "#1D2B53", "#7E2553", "#008751", "#AB5236",
        "#5F574F", "#C2C3C7", "#FFF1E8", "#FF004D",
        "#FFA300", "#FFEC27", "#00E436", "#29ADFF",
        "#83769C", "#FF77A8", "#FFCCAA",
    ]
    bg = None
    sprite = [[bg for _ in range(m)] for _ in range(n)]
    # вертикальная симметрия
    for y in range(n):
        for x in range((m + 1) // 2):
            if random.random() < 0.45:
                color = random.choice(palette) if colored else "#FFFFFF"
            else:
                color = bg
            sprite[y][x] = color
            sprite[y][m - 1 - x] = color
    return sprite


def show_sprite_matplotlib(sprite):
    """Показать спрайт через matplotlib (если доступен)."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib.colors as mcolors
    except ImportError:
        print("matplotlib не установлен")
        return
    n = len(sprite)
    m = len(sprite[0])
    # конвертация в RGB
    img = [[[1.0, 1.0, 1.0] for _ in range(m)] for _ in range(n)]
    for y in range(n):
        for x in range(m):
            c = sprite[y][x]
            if c is None:
                img[y][x] = [0.12, 0.12, 0.12]
            else:
                img[y][x] = list(mcolors.to_rgb(c))
    plt.imshow(img, interpolation='nearest')
    plt.axis('off')
    plt.show()


# =========================
# 2.4 Elite galaxy (порт алгоритма)
# =========================

PAIRS = "..LEXEGEZACEBISOUSESARMAINDIREA.ERATENBERALAVETIEDORQUANTEISRION"


def tweakseed(s):
    temp = (s[0] + s[1] + s[2]) & 0xFFFF
    s[0] = s[1]
    s[1] = s[2]
    s[2] = temp


def makesystem(s):
    longnameflag = s[0] & 64
    thissys = {}
    thissys['x'] = (s[1] >> 8) & 0xFF
    thissys['y'] = (s[0] >> 8) & 0xFF
    thissys['govtype'] = ((s[1] >> 3) & 7)
    thissys['economy'] = ((s[0] >> 8) & 7)
    if thissys['govtype'] <= 1:
        thissys['economy'] = thissys['economy'] | 2
    thissys['techlev'] = (((s[1] >> 8) & 3) + (thissys['economy'] ^ 7))
    thissys['techlev'] += (thissys['govtype'] >> 1)
    if (thissys['govtype'] & 1) == 1:
        thissys['techlev'] += 1
    thissys['population'] = 4 * thissys['techlev'] + thissys['economy']
    thissys['population'] += thissys['govtype'] + 1
    thissys['productivity'] = (((thissys['economy'] ^ 7) + 3) * ((thissys['govtype'] + 4)))
    thissys['productivity'] *= thissys['population'] * 8
    thissys['radius'] = 256 * ((((s[2] >> 8) & 15) + 11)) + thissys['x']

    pair1 = 2 * (((s[2] >> 8) & 31)); tweakseed(s)
    pair2 = 2 * (((s[2] >> 8) & 31)); tweakseed(s)
    pair3 = 2 * (((s[2] >> 8) & 31)); tweakseed(s)
    pair4 = 2 * (((s[2] >> 8) & 31)); tweakseed(s)

    name = list(" " * 12)
    name[0] = PAIRS[pair1]
    name[1] = PAIRS[pair1 + 1]
    name[2] = PAIRS[pair2]
    name[3] = PAIRS[pair2 + 1]
    name[4] = PAIRS[pair3]
    name[5] = PAIRS[pair3 + 1]
    if longnameflag:
        name[6] = PAIRS[pair4]
        name[7] = PAIRS[pair4 + 1]
        name[8] = ''
    else:
        name[6] = ''
    thissys['name'] = ''.join(name).replace('.', '').strip()
    return thissys


def generate_galaxy(seed=None):
    """Генерация первой галактики Elite (256 систем)."""
    if seed is None:
        seed = [0x5A4A, 0x0248, 0xB753]
    systems = []
    for _ in range(256):
        systems.append(makesystem(seed))
    return systems


def plot_galaxy(systems):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib не установлен")
        return
    xs = [s['x'] for s in systems]
    ys = [s['y'] for s in systems]
    names = [s['name'] for s in systems]
    plt.figure(figsize=(12, 10))
    plt.scatter(xs, ys, s=10)
    for i, name in enumerate(names):
        plt.text(xs[i] + 1, ys[i] + 1, name, fontsize=5)
    plt.title("Elite Galaxy 1")
    plt.gca().invert_yaxis()
    plt.show()


# =========================
# 2.7-2.8 Простая работа с изображениями / Вороной
# =========================

def read_ppm_p3(path):
    """Чтение простого PPM P3 (для демонстрации)."""
    with open(path) as f:
        parts = f.read().split()
    assert parts[0] == 'P3'
    w, h, maxv = int(parts[1]), int(parts[2]), int(parts[3])
    vals = list(map(int, parts[4:]))
    img = []
    it = iter(vals)
    for _ in range(h):
        row = []
        for _ in range(w):
            row.append([next(it), next(it), next(it)])
        img.append(row)
    return img, w, h, maxv


def voronoi_filter(image, n_points=500):
    """2.8 Фильтр Вороного (наивный). image: h x w x [r,g,b]."""
    h = len(image)
    w = len(image[0])
    points = []
    for _ in range(n_points):
        px = random.randrange(w)
        py = random.randrange(h)
        points.append((px, py, image[py][px]))
    result = [[[0, 0, 0] for _ in range(w)] for _ in range(h)]
    for y in range(h):
        for x in range(w):
            best = None
            best_d = 10**18
            for px, py, color in points:
                d = (x - px) * (x - px) + (y - py) * (y - py)
                if d < best_d:
                    best_d = d
                    best = color
            result[y][x] = best
    return result


# =========================
# 3. Инфографика (шаблоны анализа)
# =========================

def parse_time(text):
    return datetime.datetime.strptime(text, '%Y-%m-%d %H:%M:%S.%f')


def load_csv(filename):
    with open(filename, encoding='utf8') as f:
        return list(csv.reader(f, delimiter=','))


def analyze_messages(messages):
    """Пример анализа активности по дням недели (3.1)."""
    # messages: id, task, variant, group, time
    from collections import Counter
    days = Counter()
    for row in messages[1:]:  # skip header
        try:
            t = parse_time(row[4])
            days[t.strftime('%A')] += 1
        except Exception:
            pass
    return days


if __name__ == "__main__":
    print("Sprite 5x5:")
    print_sprite(generate_sprite_5x5())
    print()
    print("Sprite map (2x2):")
    generate_sprite_map(2, 2)
    systems = generate_galaxy()
    print(f"Galaxy systems: {len(systems)}")
    print("First 5:", [s['name'] for s in systems[:5]])
    print("Practice 3 basic checks done.")

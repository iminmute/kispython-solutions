"""
Практическое занятие №3 — решения (с графикой).
Генерирует изображения/графики в папку practice3_outputs.
"""

import random
import math
import csv
import datetime
from pathlib import Path
from collections import Counter

import matplotlib
matplotlib.use("Agg")  # headless-safe
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
import numpy as np


OUT = Path(__file__).resolve().parent / "practice3_outputs"
OUT.mkdir(exist_ok=True)


# =========================
# 1. Модули (ответы/демо)
# =========================
# 1.1 Циклический импорт:
# a.py: import b; X = 1
# b.py: import a; print(a.X) -> AttributeError (partially initialized module)
#
# 1.2 Модуль загружается один раз (кэш в sys.modules).
#
# 1.3 Нельзя переприсваивать импортированное имя; нужно:
# import some_module; some_module.GLOBAL_VAR = 42
#
# 1.4 Контроль экспорта: __all__ = ["public_func", "PublicClass"]

def load_config(filename):
    """1.5 Загрузка Python-конфига."""
    config = {}
    with open(filename, encoding="utf-8") as f:
        code = f.read()
    exec(code, {"__builtins__": __builtins__}, config)
    return {k: v for k, v in config.items() if not k.startswith("_")}


# =========================
# 2. Процедурная графика
# =========================

def generate_sprite_5x5():
    """2.1 Случайный спрайт 5x5 с вертикальной симметрией."""
    sprite = [[0] * 5 for _ in range(5)]
    for y in range(5):
        for x in range(3):
            val = random.randint(0, 1)
            sprite[y][x] = val
            sprite[y][4 - x] = val
    return sprite


def sprite_to_array(sprite, color=(0.2, 0.8, 0.4), bg=(0.08, 0.08, 0.1)):
    n = len(sprite)
    m = len(sprite[0])
    img = np.zeros((n, m, 3), dtype=float)
    for y in range(n):
        for x in range(m):
            img[y, x] = color if sprite[y][x] else bg
    return img


def task_2_1():
    """2.1 Несколько спрайтов 5x5."""
    fig, axes = plt.subplots(4, 8, figsize=(10, 5))
    fig.suptitle("2.1 Случайные спрайты 5x5 (симметрия)")
    for ax in axes.ravel():
        sp = generate_sprite_5x5()
        ax.imshow(sprite_to_array(sp), interpolation="nearest")
        ax.axis("off")
    plt.tight_layout()
    path = OUT / "2_1_sprites_5x5.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("saved", path)


def generate_sprite_map(rows=8, cols=12):
    """2.2 Карта спрайтов."""
    sprites = [[generate_sprite_5x5() for _ in range(cols)] for _ in range(rows)]
    cell = 5
    gap = 1
    h = rows * cell + (rows - 1) * gap
    w = cols * cell + (cols - 1) * gap
    img = np.ones((h, w, 3), dtype=float) * 0.05
    color = (0.3, 0.9, 0.5)
    for r in range(rows):
        for c in range(cols):
            sp = sprites[r][c]
            y0 = r * (cell + gap)
            x0 = c * (cell + gap)
            for y in range(cell):
                for x in range(cell):
                    if sp[y][x]:
                        img[y0 + y, x0 + x] = color
    return img


def task_2_2():
    img = generate_sprite_map(10, 16)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.imshow(img, interpolation="nearest")
    ax.set_title("2.2 Карта спрайтов")
    ax.axis("off")
    path = OUT / "2_2_sprite_map.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", path)


PICO8 = [
    "#1D2B53", "#7E2553", "#008751", "#AB5236",
    "#5F574F", "#C2C3C7", "#FFF1E8", "#FF004D",
    "#FFA300", "#FFEC27", "#00E436", "#29ADFF",
    "#83769C", "#FF77A8", "#FFCCAA",
]


def generate_sprite_nm(n=9, m=9, p=0.45, sym="vertical"):
    """2.3 Случайный спрайт NxM с цветами и симметрией."""
    bg = None
    sprite = [[bg for _ in range(m)] for _ in range(n)]
    for y in range(n):
        for x in range((m + 1) // 2):
            color = random.choice(PICO8) if random.random() < p else bg
            sprite[y][x] = color
            if sym == "vertical":
                sprite[y][m - 1 - x] = color
            elif sym == "horizontal":
                sprite[n - 1 - y][x] = color
                sprite[n - 1 - y][m - 1 - x] = color
            elif sym == "quad":
                sprite[y][m - 1 - x] = color
                sprite[n - 1 - y][x] = color
                sprite[n - 1 - y][m - 1 - x] = color
            else:
                sprite[y][m - 1 - x] = color
    # for horizontal/quad fill remaining
    if sym in ("horizontal", "quad"):
        for y in range((n + 1) // 2):
            for x in range(m):
                if sprite[y][x] is not None:
                    sprite[n - 1 - y][x] = sprite[y][x]
    return sprite


def sprite_nm_to_array(sprite, bg=(0.1, 0.1, 0.12)):
    n = len(sprite)
    m = len(sprite[0])
    img = np.zeros((n, m, 3), dtype=float)
    for y in range(n):
        for x in range(m):
            c = sprite[y][x]
            img[y, x] = mcolors.to_rgb(c) if c else bg
    return img


def task_2_3():
    fig, axes = plt.subplots(4, 8, figsize=(12, 6))
    fig.suptitle("2.3 Цветные спрайты NxM (PICO-8, симметрия)")
    syms = ["vertical", "horizontal", "quad", "vertical"]
    for i, ax in enumerate(axes.ravel()):
        sym = syms[i % len(syms)]
        sp = generate_sprite_nm(11, 11, p=0.4, sym=sym)
        ax.imshow(sprite_nm_to_array(sp), interpolation="nearest")
        ax.axis("off")
    plt.tight_layout()
    path = OUT / "2_3_sprites_color.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("saved", path)


# =========================
# 2.4 Elite galaxy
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
    if seed is None:
        seed = [0x5A4A, 0x0248, 0xB753]
    systems = []
    for _ in range(256):
        systems.append(makesystem(seed))
    return systems


def task_2_4():
    systems = generate_galaxy()
    xs = [s['x'] for s in systems]
    ys = [s['y'] for s in systems]
    names = [s['name'] for s in systems]
    sizes = [max(5, s['population']) for s in systems]
    fig, ax = plt.subplots(figsize=(12, 10), facecolor='black')
    ax.set_facecolor('black')
    ax.scatter(xs, ys, s=sizes, c='white', alpha=0.8)
    for i, name in enumerate(names):
        ax.text(xs[i] + 1.2, ys[i] + 1.2, name, fontsize=4, color='#9ad0ff')
    ax.set_title("2.4 Elite — Galaxy 1", color='white')
    ax.invert_yaxis()
    ax.tick_params(colors='white')
    for spine in ax.spines.values():
        spine.set_color('#444')
    path = OUT / "2_4_elite_galaxy.png"
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", path)
    return systems


# =========================
# 2.5 Plants (space colonization) — упрощённая реализация
# =========================

def space_colonization(width=200, height=260, n_attractors=450, d_kill=6, d_influence=60, step=5, iters=180, root=(100, 250)):
    """Упрощённый алгоритм space colonization."""
    attractors = []
    # область кроны (эллипс)
    for _ in range(n_attractors):
        x = random.uniform(20, width - 20)
        y = random.uniform(10, height - 90)
        if ((x - width/2) / (width*0.35))**2 + ((y - 80) / 70)**2 <= 1:
            attractors.append([x, y])
    if len(attractors) < 50:
        attractors = [[random.uniform(30, width-30), random.uniform(20, height-100)] for _ in range(n_attractors)]

    nodes = [[root[0], root[1], None]]  # x,y,parent
    # начальный ствол
    for i in range(1, 25):
        nodes.append([root[0] + random.uniform(-0.5, 0.5), root[1] - i * 4, len(nodes)-1])

    segments = []
    for _ in range(iters):
        if not attractors:
            break
        # nearest node for each attractor
        influence = {}
        for ai, (ax, ay) in enumerate(attractors):
            best = None
            best_d = 10**9
            for ni, (nx, ny, _) in enumerate(nodes):
                d = math.hypot(ax - nx, ay - ny)
                if d < best_d:
                    best_d = d
                    best = ni
            if best_d < d_kill:
                attractors[ai] = None
                continue
            if best_d < d_influence:
                influence.setdefault(best, []).append((ax, ay))
        attractors = [a for a in attractors if a is not None]
        if not influence:
            # grow upward a bit
            n = nodes[-1]
            nodes.append([n[0], n[1] - step, len(nodes)-1])
            continue
        new_nodes = []
        for ni, pts in influence.items():
            nx, ny, _ = nodes[ni]
            dx = sum((ax - nx) / (math.hypot(ax-nx, ay-ny) + 1e-6) for ax, ay in pts)
            dy = sum((ay - ny) / (math.hypot(ax-nx, ay-ny) + 1e-6) for ax, ay in pts)
            norm = math.hypot(dx, dy) + 1e-6
            dx, dy = dx / norm * step, dy / norm * step
            new_nodes.append([nx + dx, ny + dy, ni])
        for nn in new_nodes:
            nodes.append(nn)
            parent = nodes[nn[2]]
            segments.append((parent[0], parent[1], nn[0], nn[1]))
    # also add trunk segments
    for i, (x, y, p) in enumerate(nodes):
        if p is not None:
            px, py, _ = nodes[p]
            segments.append((px, py, x, y))
    # dedupe roughly
    return segments


def task_2_5_2_6():
    random.seed(2)
    fig, axes = plt.subplots(1, 3, figsize=(12, 5), facecolor='#f7f7f2')
    for ax in axes:
        segs = space_colonization(root=(100, 250), n_attractors=500, iters=160)
        for x1, y1, x2, y2 in segs:
            ax.plot([x1, x2], [y1, y2], color='#3b5d2a', linewidth=0.6, alpha=0.8)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title('2.5/2.6 Space colonization')
        ax.set_facecolor('#f7f7f2')
    plt.tight_layout()
    path = OUT / "2_5_2_6_plants.png"
    fig.savefig(path, dpi=160, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", path)


# =========================
# 2.7-2.9 Вороной
# =========================

def make_demo_image(w=220, h=160):
    """Синтетическое изображение для демонстрации фильтра Вороного."""
    img = np.zeros((h, w, 3), dtype=float)
    for y in range(h):
        for x in range(w):
            img[y, x] = [0.2 + 0.6 * x / w, 0.3 + 0.4 * y / h, 0.7 - 0.4 * x / w]
    # добавим фигуры
    yy, xx = np.ogrid[:h, :w]
    mask = (xx - 60)**2 + (yy - 70)**2 < 35**2
    img[mask] = [0.9, 0.8, 0.2]
    mask = (xx - 150)**2 + (yy - 90)**2 < 28**2
    img[mask] = [0.9, 0.3, 0.3]
    mask = (xx - 110)**2 + (yy - 50)**2 < 20**2
    img[mask] = [0.2, 0.9, 0.5]
    # шум
    img += np.random.default_rng(0).normal(0, 0.03, img.shape)
    return np.clip(img, 0, 1)


def voronoi_filter_fast(image, n_points=600, seed=1):
    """2.8/2.9 Фильтр Вороного (векторизованный numpy для скорости)."""
    rng = np.random.default_rng(seed)
    h, w, _ = image.shape
    px = rng.integers(0, w, size=n_points)
    py = rng.integers(0, h, size=n_points)
    colors = image[py, px]  # (n_points, 3)
    # для каждого пикселя ищем ближайшую точку (батчами по строкам)
    result = np.zeros_like(image)
    xs = np.arange(w)
    ys = np.arange(h)
    for y in range(h):
        # расстояния от всех пикселей строки до всех точек
        dx = xs[None, :] - px[:, None]  # (n_points, w)
        dy = y - py                      # (n_points,)
        dist2 = dx * dx + (dy * dy)[:, None]
        nearest = np.argmin(dist2, axis=0)
        result[y] = colors[nearest]
    return result


def task_2_8_2_9():
    img = make_demo_image(240, 160)
    v500 = voronoi_filter_fast(img, n_points=500, seed=2)
    v2000 = voronoi_filter_fast(img, n_points=2000, seed=2)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    axes[0].imshow(img)
    axes[0].set_title("Исходное (синтетическое)")
    axes[1].imshow(v500)
    axes[1].set_title("Вороной N=500")
    axes[2].imshow(v2000)
    axes[2].set_title("Вороной N=2000")
    for ax in axes:
        ax.axis('off')
    plt.tight_layout()
    path = OUT / "2_8_2_9_voronoi.png"
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print("saved", path)


# =========================
# 2.10-2.14 Воксельный ландшафт (упрощённая реализация)
# =========================

def make_heightmap(size=256, seed=0):
    rng = np.random.default_rng(seed)
    # простой fBm шум
    hmap = np.zeros((size, size), dtype=float)
    amp = 1.0
    freq = 2
    for _ in range(6):
        grid = rng.random((freq, freq))
        # upscale
        block = np.repeat(np.repeat(grid, size // freq, axis=0), size // freq, axis=1)
        hmap += amp * block[:size, :size]
        amp *= 0.5
        freq *= 2
    hmap -= hmap.min()
    hmap /= (hmap.max() + 1e-9)
    return hmap


def make_texture_from_height(heightmap):
    # цвет по высоте: вода/песок/трава/горы/снег
    h, w = heightmap.shape
    tex = np.zeros((h, w, 3), dtype=float)
    for y in range(h):
        for x in range(w):
            v = heightmap[y, x]
            if v < 0.25:
                tex[y, x] = [0.1, 0.2, 0.7]  # вода
            elif v < 0.35:
                tex[y, x] = [0.8, 0.75, 0.45]  # песок
            elif v < 0.65:
                tex[y, x] = [0.2, 0.55, 0.2]  # трава
            elif v < 0.82:
                tex[y, x] = [0.45, 0.4, 0.35]  # горы
            else:
                tex[y, x] = [0.95, 0.95, 0.98]  # снег
    return tex


def render_voxel(heightmap, texture, cam_x=120, cam_y=220, cam_h=80, horizon=90, scale_h=120, distance=180, screen_w=320, screen_h=200):
    """Упрощённый voxel-space рендер."""
    screen = np.ones((screen_h, screen_w, 3), dtype=float) * np.array([0.6, 0.8, 1.0])  # небо
    y_buffer = np.full(screen_w, screen_h, dtype=int)

    for z in range(1, distance):
        # левая и правая точки на дистанции z
        pleft_x = (-z) + cam_x
        pleft_y = (-z) + cam_y
        pright_x = (z) + cam_x
        pright_y = (-z) + cam_y

        dx = (pright_x - pleft_x) / screen_w
        dy = (pright_y - pleft_y) / screen_w

        for i in range(screen_w):
            px = int(pleft_x) % heightmap.shape[1]
            py = int(pleft_y) % heightmap.shape[0]
            height_on_screen = int((cam_h - heightmap[py, px] * 255) / z * scale_h + horizon)
            if height_on_screen < 0:
                height_on_screen = 0
            if height_on_screen < y_buffer[i]:
                color = texture[py, px]
                # простая глубинная дымка
                fog = min(1.0, z / distance)
                color = color * (1 - fog * 0.5) + np.array([0.7, 0.8, 0.95]) * (fog * 0.5)
                screen[height_on_screen:y_buffer[i], i] = color
                y_buffer[i] = height_on_screen
            pleft_x += dx
            pleft_y += dy
    return np.clip(screen, 0, 1)


def task_2_10_14():
    hmap = make_heightmap(256, seed=3)
    tex = make_texture_from_height(hmap)
    view = render_voxel(hmap, tex, cam_x=128, cam_y=220, cam_h=90, horizon=100, scale_h=120, distance=180)

    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    axes[0].imshow(tex)
    axes[0].set_title("2.14 Текстура (процедурная)")
    axes[1].imshow(hmap, cmap='terrain')
    axes[1].set_title("2.14 Карта высот")
    axes[2].imshow(view)
    axes[2].set_title("2.10-2.13 Воксельный рендер")
    for ax in axes:
        ax.axis('off')
    plt.tight_layout()
    path = OUT / "2_10_14_voxel.png"
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print("saved", path)


# =========================
# 3. Инфографика (демо на синтетических данных)
# =========================

def make_demo_messages(n=3000, seed=0):
    rng = random.Random(seed)
    rows = []
    start = datetime.datetime(2025, 2, 1, 8, 0, 0)
    for i in range(n):
        t = start + datetime.timedelta(minutes=rng.randint(0, 60*24*90), seconds=rng.randint(0, 59))
        # имитируем большую активность в будни и вечером
        if t.weekday() >= 5 and rng.random() < 0.5:
            t += datetime.timedelta(days=1)
        rows.append({
            'id': i,
            'task': f'task{rng.randint(1, 5)}',
            'variant': rng.randint(1, 40),
            'group': f'ИВБО-{rng.randint(1, 8):02d}-21',
            'time': t,
        })
    return rows


def task_3_infographics():
    msgs = make_demo_messages(4000, seed=1)

    # 3.1 по дням недели
    day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    day_counts = Counter(day_names[m['time'].weekday()] for m in msgs)
    day_vals = [day_counts[d] for d in day_names]

    # 3.2 по времени суток
    hour_counts = Counter(m['time'].hour for m in msgs)
    hours = list(range(24))
    hour_vals = [hour_counts[h] for h in hours]

    # 3.3 среднее число сообщений по задачам
    task_counts = Counter(m['task'] for m in msgs)
    # имитация количества "студентов"
    students_per_task = {t: 80 for t in task_counts}
    tasks = sorted(task_counts.keys())
    avg_msgs = [task_counts[t] / students_per_task[t] for t in tasks]

    # 3.5 по группам
    group_counts = Counter(m['group'] for m in msgs)
    groups = sorted(group_counts.keys())
    group_vals = [group_counts[g] for g in groups]

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("3. Инфографика (демо-данные)")

    axes[0, 0].bar(day_names, day_vals, color='#4C72B0')
    axes[0, 0].set_title('3.1 Активность по дням недели')
    axes[0, 0].tick_params(axis='x', rotation=20)

    axes[0, 1].plot(hours, hour_vals, marker='o', color='#DD8452')
    axes[0, 1].set_title('3.2 Активность по времени суток')
    axes[0, 1].set_xlabel('Час')
    axes[0, 1].set_xticks(hours[::2])

    axes[1, 0].bar(tasks, avg_msgs, color='#55A868')
    axes[1, 0].set_title('3.3 Среднее число сообщений на задачу')

    axes[1, 1].barh(groups, group_vals, color='#C44E52')
    axes[1, 1].set_title('3.5 Сообщений по группам')

    plt.tight_layout()
    path = OUT / "3_infographics.png"
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print("saved", path)


# =========================
# 3.11-3.12 Игры (демо/шаблон)
# =========================

def task_3_11_3_12_demo():
    # Синтетическая демонстрация, так как games.csv не входит в репозиторий
    years = list(range(1981, 1996))
    releases = [30, 55, 80, 120, 160, 190, 210, 230, 240, 220, 200, 170, 140, 110, 90]
    genres = ['Action', 'Adventure', 'RPG', 'Strategy', 'Puzzle']
    data = {g: [max(0, int(r * random.uniform(0.05, 0.45))) for r in releases] for g in genres}

    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    axes[0].bar(years, releases, color='#4C72B0')
    axes[0].set_title('3.11 Популярность лет по числу игр (демо)')
    axes[0].tick_params(axis='x', rotation=45)

    bottom = np.zeros(len(years))
    for g in genres:
        vals = np.array(data[g])
        axes[1].bar(years, vals, bottom=bottom, label=g)
        bottom += vals
    axes[1].set_title('3.12 Жанры по годам (демо)')
    axes[1].tick_params(axis='x', rotation=45)
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    path = OUT / "3_11_3_12_games_demo.png"
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)
    print("saved", path)


def main():
    random.seed(42)
    np.random.seed(42)
    task_2_1()
    task_2_2()
    task_2_3()
    systems = task_2_4()
    print(f"Galaxy systems: {len(systems)}, first 5: {[s['name'] for s in systems[:5]]}")
    task_2_5_2_6()
    task_2_8_2_9()
    task_2_10_14()
    task_3_infographics()
    task_3_11_3_12_demo()
    print("All practice 3 outputs saved to:", OUT)


if __name__ == "__main__":
    main()

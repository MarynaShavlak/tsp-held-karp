"""Усі візуалізації дослідження (matplotlib).

Рисунки тут навмисно «прив'язані» до прикладу з п'яти міст A–E: кольори кожного
міста, координати-бейджі в таблицях підзадач тощо. Кожна публічна функція
**повертає** ``matplotlib.figure.Figure`` — її можна показати в ноутбуці
(``plt.show()``) або зберегти у файл (``scripts/generate_figures.py``).

Таблиці підзадач (рівні 2–5 і замикання) будуються з повної таблиці ``best``,
яку ми наповнюємо тією ж логікою динамічного програмування, що й
:func:`tsp_held_karp.held_karp.held_karp`, але з ключами за назвами міст
(зручніше для підписів).
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from math import factorial, sqrt

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea, VPacker

from .cities import DEMO_CITIES
from .distance import build_distance_matrix, euclidean
from .i18n import t

# Демонстраційні дані, на яких побудовані всі рисунки нижче.
CITIES = DEMO_CITIES
NAMES = list(CITIES)
START = NAMES[0]                      # 'A'
REST = [c for c in NAMES if c != START]

# ---------------------------------------------------------------------------
# Палітра
# ---------------------------------------------------------------------------
CITY_FILL = {"A": "#5F5E5A", "B": "#854F0B", "C": "#0C447C", "D": "#3B6D11", "E": "#A32D2D"}
ADDED = "#D85A30"                     # коралове ребро, що додається на поточному кроці


# ---------------------------------------------------------------------------
# Низькорівневі помічники рисунка
# ---------------------------------------------------------------------------
def _dist(a, b):
    return euclidean(CITIES[a], CITIES[b])


def _label_edge(ax, a, b, color, fs=8):
    """Підпис відстані на ПРЯМОМУ ребрі, зі зсувом убік від міст."""
    x1, y1 = CITIES[a]; x2, y2 = CITIES[b]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1; L = sqrt(dx * dx + dy * dy)
    ox, oy = (-dy / L) * 0.22, (dx / L) * 0.22
    ax.text(mx + ox, my + oy, f"{_dist(a, b):.2f}", fontsize=fs, color=color,
            ha="center", va="center", zorder=5,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))


def _cities(ax, active, scale=1.0):
    """Міста: активні — яскраві, решта — бліді."""
    for nm, (x, y) in CITIES.items():
        on = nm in active
        ax.scatter(x, y, s=(480 if on else 170) * scale,
                   color=CITY_FILL[nm] if on else "#D3D1C7",
                   zorder=3, edgecolors="white", linewidths=1.5)
        ax.text(x, y, nm, color="white" if on else "#888780", ha="center", va="center",
                fontsize=(12 if on else 9) * scale, fontweight="bold", zorder=4)
    ax.set_aspect("equal"); ax.grid(True, alpha=0.25)
    ax.set_xlim(-0.6, 5.6); ax.set_ylim(-0.6, 5.6)


def draw_route(ax, route, color, title, active=None, lw=2, labels=True, scale=1.0, label_fs=8):
    """Прямі стрілки маршруту; ``labels=False`` — без підписів відстаней на ребрах."""
    active = active if active is not None else route
    for a, b in zip(route, route[1:]):
        x1, y1 = CITIES[a]; x2, y2 = CITIES[b]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=15, shrinkB=15), zorder=2)
        if labels:
            _label_edge(ax, a, b, color, label_fs)
    _cities(ax, active, scale)
    ax.set_title(title, fontsize=11)


def draw_block_route(ax, route, rad=0.18, label_final=True, lw_final=2.7, lw_block=1.9, scale=1.0, label_fs=8):
    """Блок (колір = колір передостаннього міста) + фінальне коралове ребро в кінець."""
    pred = route[-2]; bcol = CITY_FILL[pred]; n = len(route)
    for i, (a, b) in enumerate(zip(route, route[1:])):
        final = (i == n - 2)                       # останнє ребро → кінець
        col = ADDED if final else bcol
        lw = lw_final if final else lw_block
        x1, y1 = CITIES[a]; x2, y2 = CITIES[b]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, shrinkA=14, shrinkB=14,
                                    connectionstyle=f"arc3,rad={rad}"), zorder=2)
        if final and not label_final:
            continue
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1; L = sqrt(dx * dx + dy * dy)
        bx, by = -dy / L, dx / L
        off = rad * L * 0.5 + 0.28
        ax.text(mx + bx * off, my + by * off, f"{_dist(a, b):.2f}", fontsize=label_fs, color=col,
                ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))
    _cities(ax, route, scale)


# ---------------------------------------------------------------------------
# Повна таблиця підзадач `best` (та сама логіка ДП, ключі — назви міст)
# ---------------------------------------------------------------------------
def _build_best():
    best = {(frozenset([START, j]), j): (_dist(START, j), [START, j]) for j in REST}
    for size in range(3, len(NAMES) + 1):
        for sub in combinations(REST, size - 1):
            S = frozenset((START,) + sub)
            for end in sub:
                prev = S - {end}
                best[(S, end)] = min(
                    ((best[(prev, k)][0] + _dist(k, end), best[(prev, k)][1] + [end])
                     for k in sorted(prev) if k != START),   # sorted: стабільний вибір при нічиїх
                    key=lambda t: t[0])
    return best


best = _build_best()


def _pairs(r):
    """Усі (підмножина, кінець) розміру r — у тому ж порядку, що й текстове трасування."""
    out = []
    for sub in combinations(REST, r - 1):          # підмножини без A; A додаємо завжди
        S = frozenset((START,) + sub)
        for end in sorted(sub):                    # кінці — за абеткою
            out.append((S, end))
    return out


# ---------------------------------------------------------------------------
# Кольорові таблиці рівнів — налаштування
# ---------------------------------------------------------------------------
_SUB3 = [frozenset({"A", a, b}) for a, b in [("B", "C"), ("B", "D"), ("B", "E"), ("C", "D"), ("C", "E"), ("D", "E")]]
SUB_BG = dict(zip(_SUB3, ["#B9D4F2", "#B7E3AC", "#F1E994", "#F8C089", "#F4B6C9", "#D2BCEE"]))
SUB_FG = dict(zip(_SUB3, ["#245CA6", "#2C8638", "#8A7212", "#C0651A", "#B83258", "#6A40A0"]))
_SUB4 = [frozenset({"A", *t}) for t in [("B", "C", "D"), ("B", "C", "E"), ("B", "D", "E"), ("C", "D", "E")]]
SUB4_BG = dict(zip(_SUB4, ["#A9D6CE", "#E2CFA6", "#BAC6D4", "#D9BAC8"]))
SUB4_FG = dict(zip(_SUB4, ["#1F8377", "#8A6A2E", "#455C70", "#8A4A68"]))
CITY_BG = {"B": "#EADCC5", "C": "#C8D9F0", "D": "#D2E5C2", "E": "#F2CECE"}

_ROWS, _ROWS4 = ["X", "Y", "Z"], ["P", "Q", "R"]
L2COORD = {p: f"{i + 1}T" for i, p in enumerate(_pairs(2))}                        # 1T…4T
L3COORD = {p: f"{i % 4 + 1}{_ROWS[i // 4]}" for i, p in enumerate(_pairs(3))}      # 1X…4Z
L4COORD = {p: f"{i % 4 + 5}{_ROWS4[i // 4]}" for i, p in enumerate(_pairs(4))}     # 5P…8R
L5COORD = {p: f'{9 + i % 2}{["M", "N"][i // 2]}' for i, p in enumerate(_pairs(5))} # 9M…10N


def _setname(S):
    return "{" + ", ".join(sorted(S)) + "}"


def _badge(ax, txt, color):
    ax.text(0.035, 0.965, txt, transform=ax.transAxes, ha="left", va="top", fontsize=10, fontweight="bold",
            color="white", bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="none"), zorder=10)


def _table(pairs, cell, *, nrows, ncols, figsize, suptitle, sfs=13, sy=None, tight_rect=None, **adjust):
    """Спільний каркас усіх таблиць: сітка → cell(ax, S, end) → заголовок і розкладка. Повертає fig."""
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize); axes = axes.flatten()
    for ax, (S, end) in zip(axes, pairs):
        cell(ax, S, end)
    fig.suptitle(suptitle, fontsize=sfs, **({"y": sy} if sy is not None else {}))
    if tight_rect is not None:
        plt.tight_layout(rect=tight_rect)
    plt.subplots_adjust(**adjust)
    return fig


def draw_plain_table(pairs, *, bg, badge, coord, lw, label_fs, grid, figsize, suptitle, tight_rect, **adjust):
    """Рівні 2–3: проста 2-рядкова шапка + прямий маршрут."""
    def cell(ax, S, e):
        cost, route = best[(S, e)]
        ax.set_facecolor(bg(S, e))
        draw_route(ax, route, CITY_FILL[e], "", labels=True, lw=lw, scale=0.58, label_fs=label_fs)
        ax.set_title(f'{_setname(S)} → {e}\n{" → ".join(route)} = {cost:.2f}', fontsize=10, linespacing=1.6)
        _badge(ax, coord[(S, e)], badge(S, e))
    return _table(pairs, cell, nrows=grid[0], ncols=grid[1], figsize=figsize,
                  suptitle=suptitle, tight_rect=tight_rect, **adjust)


# ---------------------------------------------------------------------------
# Багатоколірний заголовок для рівнів 4–5 і замикання
# ---------------------------------------------------------------------------
WIN_G, LOSE_R, BASE = "#1C7A30", "#B3261E", "#2E2E2B"      # обраний / відкинутий / темний


def _txt(s, color=BASE, weight="normal", fs=11):
    return TextArea(s, textprops=dict(color=color, fontsize=fs, fontweight=weight))


def _pill(s, fc, fs=9.5):
    return TextArea(s, textprops=dict(color="white", fontsize=fs, fontweight="bold",
                                      bbox=dict(boxstyle="round,pad=0.2", fc=fc, ec="none")))


def _row(segs):
    return HPacker(children=segs, align="center", pad=0, sep=0)


def _place_title(ax, rows, gap=16):
    ax.add_artist(AnnotationBbox(VPacker(children=rows, align="center", pad=0, sep=6), (0.5, 1.0),
                  xycoords="axes fraction", xybox=(0, gap), boxcoords="offset points",
                  box_alignment=(0.5, 0.0), frameon=False, pad=0, annotation_clip=False))


def rich_title(ax, S, end, head_fg, pill_coord, pill_fg, fs=11, gap=16):
    """Шапка {A, B, C} → end + кандидати: зелений обраний / червоні відкинуті."""
    sub = S - {end}
    hdr = [_txt("{ ", fs=fs)]
    for i, v in enumerate(sorted(S)):
        hdr.append(_txt(v, color=(BASE if v == end else head_fg[sub]), weight="bold", fs=fs))
        if i < len(S) - 1:
            hdr.append(_txt(", ", fs=fs))
    hdr += [_txt(" } → ", fs=fs), _txt(end, color=BASE, weight="bold", fs=fs),
            _txt(f" = {best[(S, end)][0]:.2f}", fs=fs)]
    rows = [_row(hdr)]
    preds = sorted(k for k in sub if k != START)
    kb = min(preds, key=lambda k: best[(sub, k)][0] + _dist(k, end))      # обраний передостанній
    for k in preds:
        sc, sp = best[(sub, k)]
        es = "+".join(f"{_dist(a, b):.2f}" for a, b in zip(sp, sp[1:])); ed = _dist(k, end)
        clr = WIN_G if k == kb else LOSE_R
        rows.append(_row([_txt(f'({"→".join(sp)}) ', color=clr, fs=fs),
                          _pill(pill_coord[(sub, k)], pill_fg(sub, k), fs=fs - 1.5),
                          _txt(f" = {sc:.2f}({es}) + {ed:.2f} = {sc + ed:.2f}" + ("  ✓" if k == kb else ""),
                               color=clr, fs=fs)]))
    _place_title(ax, rows, gap)


def draw_rich_table(pairs, *, bg, badge, head_fg, pill_coord, pill_fg, badge_coord, scale, label_fs,
                    grid, figsize, suptitle, sy, sfs=14, **adjust):
    """Рівні 4–5: багатоколірна шапка + кандидати."""
    def cell(ax, S, e):
        sub = S - {e}
        ax.set_facecolor(bg[sub])
        draw_block_route(ax, best[(S, e)][1], label_final=True, scale=scale, label_fs=label_fs)
        rich_title(ax, S, e, head_fg, pill_coord, pill_fg)
        _badge(ax, badge_coord[(S, e)], badge[sub])
    return _table(pairs, cell, nrows=grid[0], ncols=grid[1], figsize=figsize,
                  suptitle=suptitle, sfs=sfs, sy=sy, **adjust)


# ---- увесь конфіг кожного рівня — одним записом ----
TABLES = {
    2: dict(kind="plain", pairs=2, grid=(1, 4), whe=(3.5, 3.5, 1.4),
            bg=lambda S, e: CITY_BG[e], badge=lambda S, e: CITY_FILL[e], coord=L2COORD,
            lw=2.4, label_fs=7.5, suptitle="Рівень 2 (база) як таблиця — прямі ребра A→X; колір = кінцеве місто",
            tight_rect=[0, 0, 1, 0.9], adjust=dict(top=0.8, wspace=0.18)),
    3: dict(kind="plain", pairs=3, grid=(3, 4), whe=(3.5, 3.5, 1.6),
            bg=lambda S, e: SUB_BG[S], badge=lambda S, e: SUB_FG[S], coord=L3COORD,
            lw=2, label_fs=7, suptitle="Рівень 3 як таблиця — колір = підмножина (її блоки переходять у рівень 4)",
            tight_rect=[0, 0, 1, 0.965], adjust=dict(hspace=0.42)),
    4: dict(kind="rich", pairs=4, grid=(3, 4), whe=(4.85, 3.3, 5.8),
            bg=SUB_BG, badge=SUB_FG, head_fg=SUB_FG, pill_coord=L3COORD,
            pill_fg=lambda sub, k: SUB_FG[sub], badge_coord=L4COORD, scale=0.58, label_fs=7, sy=0.992,
            suptitle="Рівень 4 як таблиця — колір = підмножина-джерело; зелене = обраний, червоне = відкинутий",
            adjust=dict(left=0.03, right=0.99, top=0.885, bottom=0.03, hspace=0.74, wspace=0.13)),
    5: dict(kind="rich", pairs=5, grid=(2, 2), whe=(5.8, 3.5, 5.0),
            bg=SUB4_BG, badge=SUB4_FG, head_fg=SUB4_FG, pill_coord=L4COORD,
            pill_fg=lambda sub, k: SUB_FG[sub - {k}], badge_coord=L5COORD, scale=0.6, label_fs=8, sy=0.99,
            suptitle="Рівень 5 як таблиця — колір = підмножина-джерело з 4 міст; плашки = комірки рівня 4 (5P…8R)",
            adjust=dict(left=0.04, right=0.99, top=0.86, bottom=0.04, hspace=0.62, wspace=0.1)),
}


def draw_level(level):
    """Малює таблицю підзадач для рівня 2–5 і повертає fig."""
    cfg = dict(TABLES[level])
    cfg["suptitle"] = t(cfg["suptitle"])   # переклад у місці рендера (TABLES — константи модуля)
    kind = cfg.pop("kind")
    pairs = _pairs(cfg.pop("pairs"))
    w, h, extra = cfg.pop("whe"); rows, cols = cfg["grid"]
    cfg["figsize"] = (w * cols, h * rows + extra)
    adjust = cfg.pop("adjust")
    renderer = draw_plain_table if kind == "plain" else draw_rich_table
    return renderer(pairs, **cfg, **adjust)


def draw_closing(pw=5.6, ph=3.5):
    """Таблиця замикання: шлях рівня 5 + ребро назад у старт. Повертає fig."""
    S5 = frozenset(CITIES)
    tours = {e: best[(S5, e)][0] + _dist(e, START) for e in REST}
    mn = min(tours.values())

    def cell(ax, S, j):
        sub = S - {j}; l5cost, l5path = best[(S, j)]; closed = l5path + [START]
        win = abs(tours[j] - mn) < 1e-9; clr = WIN_G if win else LOSE_R
        ax.set_facecolor(SUB4_BG[sub])
        draw_block_route(ax, closed, label_final=True, scale=0.6, label_fs=8)
        hdr = [_txt(t("повний тур через "), fs=11), _txt(j, color=SUB4_FG[sub], weight="bold", fs=11),
               _txt(f" = {tours[j]:.2f}", weight="bold", fs=11),
               _txt("  ✓" if win else "", color=WIN_G, weight="bold", fs=11)]
        line = [_txt(f'({"→".join(l5path)}) ', color=clr, fs=11), _pill(L5COORD[(S, j)], SUB4_FG[sub], fs=9.5),
                _txt(f" + {j}→A = {l5cost:.2f} + {_dist(j, START):.2f} = {tours[j]:.2f}", color=clr, fs=11)]
        _place_title(ax, [_row(hdr), _row(line)])
    return _table(_pairs(5), cell, nrows=2, ncols=2, figsize=(pw * 2, ph * 2 + 3.4),
                  suptitle=t("Замикання як таблиця — шлях рівня 5 (плашка) + ребро назад у A; "
                             "✓ = оптимальний тур (мінімум = {mn:.2f})").format(mn=mn),
                  sy=0.99, left=0.04, right=0.99, top=0.88, bottom=0.04, hspace=0.42, wspace=0.1)


# ---------------------------------------------------------------------------
# Окремі рисунки
# ---------------------------------------------------------------------------
def plot_distance_matrix(cities=CITIES, distance_matrix=None):
    """Теплова карта матриці відстаней із підписаними значеннями."""
    if distance_matrix is None:
        distance_matrix = build_distance_matrix(cities)
    names = list(cities.keys())
    M = np.array(distance_matrix)
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(M, cmap="Blues")
    ax.set_xticks(range(len(names))); ax.set_xticklabels(names)
    ax.set_yticks(range(len(names))); ax.set_yticklabels(names)
    ax.set_xlabel(t("До міста")); ax.set_ylabel(t("Від міста"))
    for i in range(len(names)):
        for j in range(len(names)):
            val = M[i, j]
            color = "white" if val > M.max() * 0.6 else "#0C447C"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=color)
    ax.set_title(t("Матриця відстаней між містами"))
    fig.colorbar(im, label=t("Відстань"))
    plt.tight_layout()
    return fig


def plot_cities_graph(cities=CITIES):
    """Усі міста й ребра між кожною парою з підписами відстаней."""
    names = list(cities.keys())
    fig, ax = plt.subplots(figsize=(7, 6))
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            x1, y1 = cities[a]; x2, y2 = cities[b]
            ax.plot([x1, x2], [y1, y2], color="#B5D4F4", lw=1, zorder=1)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            L = sqrt(dx * dx + dy * dy)
            ox, oy = (-dy / L) * 0.22, (dx / L) * 0.22
            d = euclidean(cities[a], cities[b])
            ax.text(mx + ox, my + oy, f"{d:.2f}", fontsize=8, color="#185FA5",
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85),
                    zorder=2)
    for name, (x, y) in cities.items():
        ax.scatter(x, y, s=600, color="#4F86C6", zorder=3, edgecolors="white", linewidths=2)
        ax.text(x, y, name, color="white", ha="center", va="center",
                fontsize=14, fontweight="bold", zorder=4)
    ax.set_title(t("Відстані між усіма парами міст"))
    ax.set_xlabel("X"); ax.set_ylabel("Y")
    ax.grid(True, alpha=0.3); ax.set_aspect("equal")
    plt.tight_layout()
    return fig


def plot_optimal_route(cities=CITIES, route=None, length=None):
    """Знайдений оптимальний маршрут стрілками."""
    if route is None:
        from .held_karp import held_karp
        dm = build_distance_matrix(cities)
        length, idx = held_karp(dm)
        names = list(cities.keys())
        route = [names[i] for i in idx]
    fig, ax = plt.subplots(figsize=(7, 6))
    for i in range(len(route) - 1):
        x1, y1 = cities[route[i]]
        x2, y2 = cities[route[i + 1]]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#E07A5F", lw=2.2,
                                    shrinkA=20, shrinkB=20), zorder=2)
    for name, (x, y) in cities.items():
        ax.scatter(x, y, s=600, color="#4F86C6", zorder=3, edgecolors="white", linewidths=2)
        ax.text(x, y, name, color="white", ha="center", va="center",
                fontsize=15, fontweight="bold", zorder=4)
    title = t("Оптимальний маршрут: {route}").format(route=" → ".join(route))
    if length is not None:
        title += "\n" + t("Довжина ≈ {length:.2f}").format(length=length)
    ax.set_title(title)
    ax.set_xlabel("X"); ax.set_ylabel("Y")
    ax.grid(True, alpha=0.3); ax.set_aspect("equal")
    plt.tight_layout()
    return fig


def plot_brute_vs_dp():
    """Схема: перебір (спільне рахується знову) vs ДП (рахуємо раз)."""
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    for ax in (axL, axR):
        ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    axL.set_title(t("Перебір: спільний початок рахується ЗНОВУ"), fontsize=12.5, fontweight="bold", color="#B3261E")
    for rt, y in [("A → C → B → D → E → A", 0.80), ("A → C → E → D → B → A", 0.63), ("A → C → D → B → E → A", 0.46)]:
        axL.text(0.05, y, "A → C", fontsize=14, fontweight="bold", color="white", va="center",
                 bbox=dict(boxstyle="round,pad=0.25", fc="#B3261E", ec="none"))
        axL.text(0.27, y, rt[len("A → C"):], fontsize=14, color="#2E2E2B", va="center")
    axL.text(0.5, 0.16, t("Сегмент A→C (і довші спільні початки) у кожному\nз 24 маршрутів сумується наново — зайва робота."),
             fontsize=11, ha="center", va="center", color="#555", style="italic")
    axR.set_title(t("DP: блок рахується РАЗ → використовується багато"), fontsize=12.5, fontweight="bold", color="#1C7A30")
    axR.text(0.17, 0.5, "{A, C} → C\n= 2.83", fontsize=12, fontweight="bold", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.4", fc="#C8D9F0", ec="#245CA6", lw=2))
    for txt, yy in [("{A, B, C} → B", 0.84), ("{A, C, D} → D", 0.5), ("{A, C, E} → E", 0.16)]:
        axR.annotate("", xy=(0.63, yy), xytext=(0.30, 0.5),
                     arrowprops=dict(arrowstyle="-|>", color="#245CA6", lw=2))
        axR.text(0.80, yy, txt, fontsize=11, ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#EAF1FB", ec="#9DBCE3"))
    axR.text(0.5, 0.03, t("обчислено 1 раз  →  підставлено у 3 комірки рівня 3"),
             fontsize=11, ha="center", color="#1C7A30", fontweight="bold")
    plt.tight_layout()
    return fig


def plot_block_reuse(cities=CITIES):
    """Стовпчикова діаграма: скільки разів використовується кожен блок за рівнями."""
    n = len(cities)
    uses = Counter()
    for r in range(3, n + 1):
        for S, end in _pairs(r):
            prev = S - {end}
            for k in prev:
                if k != START:
                    uses[(prev, k)] += 1
    full = frozenset(cities)
    for end in sorted(c for c in cities if c != START):
        uses[(full, end)] += 1

    levels, per_use = [], []
    for r in range(2, n + 1):
        blocks = [(S, e) for (S, e) in best if len(S) == r]
        if blocks:
            levels.append(t("рівень {r}").format(r=r))
            per_use.append(min(uses[(S, e)] for (S, e) in blocks))
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    bars = ax.bar(levels, per_use, color=["#245CA6", "#2C8638", "#C0651A", "#8A4A68"])
    ax.bar_label(bars, fmt="%d×", fontsize=13, fontweight="bold")
    ax.set_ylabel(t("використань кожного блоку"))
    ax.set_title(t("Кожен блок рахується раз, а використовується далі стільки разів"))
    ax.set_ylim(0, max(per_use) + 0.8); ax.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    return fig


def plot_complexity_growth(max_n=15):
    """Порівняння зростання O(n!) проти O(n^2 * 2^n) у лог-шкалі."""
    ns = list(range(2, max_n + 1))
    brute = [factorial(n) for n in ns]
    hk = [n ** 2 * 2 ** n for n in ns]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(ns, brute, "o-", label=t("Повний перебір  O(n!)"), color="#E07A5F")
    ax.plot(ns, hk, "s-", label=t("Хелда–Карпа  O(n²·2ⁿ)"), color="#4F86C6")
    ax.set_yscale("log")
    ax.set_xlabel(t("Кількість міст n"))
    ax.set_ylabel(t("Кількість операцій (лог. шкала)"))
    ax.set_title(t("Зростання обсягу обчислень"))
    ax.legend(); ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig

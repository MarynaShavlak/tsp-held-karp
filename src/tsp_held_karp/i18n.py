# -*- coding: utf-8 -*-
"""Двомовні підписи для рисунків (uk за замовчуванням / en).

``t(s)`` повертає ``s`` для мови за замовчуванням або переклад для іншої.
Ключ — сам вихідний (український) рядок, тож UA-вивід лишається байт-у-байт
незмінним: коли ``LANG == "uk"``, функція повертає аргумент без змін.

Оркестратор (``scripts/generate_figures.py``) перемикає мову через
``set_lang("en")`` і кладе рисунки в ``images/en/``. Рядки з {плейсхолдерами}
використовуються як ``t(шаблон).format(...)``.
"""

from __future__ import annotations

LANG = "uk"  # мова за замовчуванням (= вихідна мова рядків-ключів)


def set_lang(lang: str) -> None:
    """Встановити мову підписів: ``"uk"`` (типово) або ``"en"``."""
    global LANG
    assert lang in ("uk", "en"), lang
    LANG = lang


#: Вихідний (uk) рядок -> переклад (en). Лише те, що реально потрапляє у рисунки.
_EN = {
    # --- таблиці рівнів (suptitle у draw_level) ---
    "Рівень 2 (база) як таблиця — прямі ребра A→X; колір = кінцеве місто":
        "Level 2 (base) as a table — direct edges A→X; color = ending city",
    "Рівень 3 як таблиця — колір = підмножина (її блоки переходять у рівень 4)":
        "Level 3 as a table — color = subset (its blocks feed level 4)",
    "Рівень 4 як таблиця — колір = підмножина-джерело; зелене = обраний, червоне = відкинутий":
        "Level 4 as a table — color = source subset; green = chosen, red = rejected",
    "Рівень 5 як таблиця — колір = підмножина-джерело з 4 міст; плашки = комірки рівня 4 (5P…8R)":
        "Level 5 as a table — color = 4-city source subset; badges = level-4 cells (5P…8R)",
    # --- замикання (draw_closing) ---
    "Замикання як таблиця — шлях рівня 5 (плашка) + ребро назад у A; ✓ = оптимальний тур (мінімум = {mn:.2f})":
        "Closing as a table — level-5 path (badge) + edge back to A; ✓ = optimal tour (minimum = {mn:.2f})",
    "повний тур через ": "full tour via ",
    # --- матриця відстаней (plot_distance_matrix) ---
    "До міста": "To city",
    "Від міста": "From city",
    "Матриця відстаней між містами": "Distance matrix between cities",
    "Відстань": "Distance",
    # --- граф міст (plot_cities_graph) ---
    "Відстані між усіма парами міст": "Distances between all pairs of cities",
    # --- оптимальний маршрут (plot_optimal_route) ---
    "Оптимальний маршрут: {route}": "Optimal route: {route}",
    "Довжина ≈ {length:.2f}": "Length ≈ {length:.2f}",
    # --- перебір vs ДП (plot_brute_vs_dp) ---
    "Перебір: спільний початок рахується ЗНОВУ":
        "Brute force: the shared prefix is computed AGAIN",
    "Сегмент A→C (і довші спільні початки) у кожному\nз 24 маршрутів сумується наново — зайва робота.":
        "Segment A→C (and longer shared prefixes) is re-summed\nin each of the 24 routes — wasted work.",
    "DP: блок рахується РАЗ → використовується багато":
        "DP: a block is computed ONCE → reused many times",
    "обчислено 1 раз  →  підставлено у 3 комірки рівня 3":
        "computed once  →  plugged into 3 cells of level 3",
    # --- повторне використання блоків (plot_block_reuse) ---
    "рівень {r}": "level {r}",
    "використань кожного блоку": "uses of each block",
    "Кожен блок рахується раз, а використовується далі стільки разів":
        "Each block is computed once and then reused this many times",
    # --- зростання складності (plot_complexity_growth) ---
    "Повний перебір  O(n!)": "Brute force  O(n!)",
    "Хелда–Карпа  O(n²·2ⁿ)": "Held–Karp  O(n²·2ⁿ)",
    "Кількість міст n": "Number of cities n",
    "Кількість операцій (лог. шкала)": "Number of operations (log scale)",
    "Зростання обсягу обчислень": "Growth of computational work",
}


def t(s: str) -> str:
    """Повернути підпис мовою ``LANG`` (ключ — вихідний рядок)."""
    if LANG == "uk":
        return s            # мова за замовчуванням: жодного пошуку, байт-у-байт
    return _EN.get(s, s)    # відсутній ключ -> безпечно повертаємо вихідний рядок

"""Алгоритм Хелда–Карпа (динамічне програмування) для задачі комівояжера.

Замість перебору всіх ``n!`` маршрутів алгоритм розбиває задачу на підзадачі
*«найкоротший шлях зі старту через підмножину міст S із кінцем у місті j»*,
запам'ятовує їх (мемоізація) і складає з них більші. Складність — ``O(n^2 * 2^n)``
за часом і ``O(n * 2^n)`` за пам'яттю: експоненційно, але набагато краще за
факторіальний перебір.

Функції приймають **матрицю відстаней** (``distance_matrix[i][j]`` — відстань від
міста ``i`` до ``j``), де місто з індексом 0 вважається стартом.
"""

from __future__ import annotations

from itertools import combinations
from typing import List, Sequence, Tuple

Matrix = Sequence[Sequence[float]]
Result = Tuple[float, List[int]]


def held_karp(distance_matrix: Matrix) -> Result:
    """Точний найкоротший замкнений маршрут методом динамічного програмування.

    Повертає ``(мінімальна_відстань, шлях)``, де ``шлях`` — список індексів міст,
    що починається і закінчується стартом (0).
    """
    n = len(distance_matrix)  # кількість міст

    # dp — таблиця динамічного програмування.
    # Ключ: (підмножина міст як frozenset, останнє місто в цій підмножині).
    # Значення: (мінімальна відстань зі старту до цього міста через підмножину,
    #            сам шлях у вигляді списку індексів).

    # --- БАЗА ---
    # Підмножини з двох міст {старт(0), i}: шлях 0 -> i.
    dp = {(frozenset([0, i]), i): (distance_matrix[0][i], [0, i]) for i in range(1, n)}
    # Відстань зі старту до самого себе — 0.
    dp[(frozenset([0]), 0)] = (0, [0])

    # --- НАРОЩУЄМО ПІДМНОЖИНИ за розміром r ---
    for r in range(2, n + 1):
        # Усі підмножини з r міст, обраних серед НЕпочаткових міст (1..n-1)
        for subset in combinations(range(1, n), r):
            subset = frozenset(subset) | frozenset([0])  # додаємо старт

            # Пробуємо зробити кожне місто підмножини кінцевим (next_city)
            for next_city in subset:
                if next_city == 0:
                    continue  # старт не може бути кінцем проміжного шляху

                # Підмножина без кінцевого міста — її розв'язок уже відомий
                prev_subset = subset - frozenset([next_city])

                # Найкоротший шлях у next_city = найкращий варіант серед усіх
                # передостанніх міст last_city з попередньої підмножини.
                dp[(subset, next_city)] = min(
                    (
                        dp[(prev_subset, last_city)][0]
                        + distance_matrix[last_city][next_city],
                        dp[(prev_subset, last_city)][1] + [next_city],
                    )
                    for last_city in prev_subset
                    if last_city != 0
                )

    # --- ЗАМИКАЄМО МАРШРУТ ---
    # До кожного шляху через усі міста додаємо повернення до старту (індекс 0)
    # і беремо мінімум.
    all_cities = frozenset(range(n))
    result = min(
        (
            dp[(all_cities, last_city)][0] + distance_matrix[last_city][0],
            dp[(all_cities, last_city)][1] + [0],
        )
        for last_city in range(1, n)
    )
    return result  # (мінімальна відстань, оптимальний шлях у індексах)


def held_karp_traced(distance_matrix: Matrix, names: List[str]) -> Result:
    """Те саме, що :func:`held_karp`, але **друкує заповнення таблиці dp** по рівнях.

    У виводі видно, як кожне нове значення складається з готового блоку рівнем
    нижче плюс одне нове ребро. Використовує ANSI-кольори (Jupyter і більшість
    терміналів показують їх кольоровими).
    """
    n = len(distance_matrix)
    dp = {(frozenset([0, i]), i): (distance_matrix[0][i], [0, i]) for i in range(1, n)}
    dp[(frozenset([0]), 0)] = (0, [0])

    # ANSI-акценти (Jupyter показує кольори й жирний шрифт у виводі)
    R = "\033[0m"; B = "\033[1m"; DIM = "\033[2m"
    HEAD = "\033[1m\033[96m"      # заголовок рівня — жирний блакитний
    SET = "\033[1m"               # підмножина — жирна
    END = "\033[1m\033[95m"       # кінцеве місто — жирне пурпурове
    COST = "\033[1m\033[92m"      # вартість — жирна зелена
    BLK = "\033[94m"              # готовий блок (число) — синій
    EDG = "\033[33m"              # нове ребро (число) — жовтогарячий
    PATH = "\033[36m"             # шлях — блакитний
    WIN = "\033[1m\033[92m"       # оптимум — жирний зелений

    def fmt(path):
        return " → ".join(names[i] for i in path)

    def fmt_set(s):
        return "{" + ", ".join(sorted(names[i] for i in s)) + "}"

    print(f"{DIM}Підказка:{R} вартість = ({BLK}готовий блок{R} + {EDG}нове ребро{R}); шлях у форматі A→…→кінець.")
    print(f"{HEAD}=== БАЗА: підмножини з 2 міст ==={R}")
    for (s, last), (cost, path) in dp.items():
        if len(s) == 2:
            print(f"  {SET}{fmt_set(s)}{R}, кінець {END}{names[last]}{R}: "
                  f"{COST}{cost:>5.2f}{R} {DIM}(пряме ребро {names[0]}→{names[last]}){R}   {PATH}{fmt(path)}{R}")

    for r in range(2, n + 1):
        new_entries = []
        for subset in combinations(range(1, n), r):
            subset = frozenset(subset) | frozenset([0])
            for next_city in subset:
                if next_city == 0:
                    continue
                prev_subset = subset - frozenset([next_city])
                dp[(subset, next_city)] = min(
                    (dp[(prev_subset, last_city)][0] + distance_matrix[last_city][next_city],
                     dp[(prev_subset, last_city)][1] + [next_city])
                    for last_city in prev_subset if last_city != 0
                )
                new_entries.append((subset, next_city))
        if new_entries:
            print(f"\n{HEAD}=== РІВЕНЬ: підмножини з {r + 1} міст ==={R}")
            for (s, last) in new_entries:
                cost, path = dp[(s, last)]
                prev_last = path[-2]                                  # хто стояв перед кінцем
                block = dp[(s - frozenset([last]), prev_last)][0]     # готова вартість блоку
                edge = distance_matrix[prev_last][last]               # нове ребро
                print(f"  {SET}{fmt_set(s)}{R}, кінець {END}{names[last]}{R}: "
                      f"{COST}{cost:>5.2f}{R} {DIM}(= {R}{BLK}{block:>5.2f}{R} {DIM}+{R} {EDG}{edge:.2f}{R}{DIM}){R}   "
                      f"{PATH}{fmt(path)}{R}")

    all_cities = frozenset(range(n))
    result = min(
        (dp[(all_cities, last)][0] + distance_matrix[last][0],
         dp[(all_cities, last)][1] + [0])
        for last in range(1, n)
    )
    best_last = result[1][-2]                                         # передостаннє місто перед поверненням
    l5 = dp[(all_cities, best_last)][0]; ret = distance_matrix[best_last][0]
    print(f"\n{HEAD}=== ЗАМИКАЄМО МАРШРУТ (повернення до {names[0]}) ==={R}")
    print(f"  {B}Оптимально:{R} {WIN}{result[0]:.2f}{R} "
          f"{DIM}(= {R}{BLK}{l5:.2f}{R} {DIM}шлях рівня {n} +{R} {EDG}{ret:.2f}{R} {DIM}ребро {names[best_last]}→{names[0]}){R}   "
          f"{WIN}{fmt(result[1])}{R}")
    return result


def count_operations(n: int) -> int:
    """Орієнтовна кількість операцій Хелда–Карпа для ``n`` міст: ``n^2 * 2^n``."""
    return n ** 2 * 2 ** n

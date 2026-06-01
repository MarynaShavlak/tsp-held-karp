"""Демонстрація: запускає обидва алгоритми на прикладі з п'яти міст.

Запуск із кореня репозиторію::

    python scripts/run_demo.py
"""

from __future__ import annotations

import os
import sys

# Дозволяє запуск без встановлення пакета: додаємо src/ у шлях пошуку модулів.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from tsp_held_karp import (  # noqa: E402
    DEMO_CITIES,
    build_distance_matrix,
    held_karp,
    held_karp_traced,
    solve_brute_force,
)  # noqa: E402


def main() -> None:
    cities = DEMO_CITIES
    names = list(cities.keys())
    matrix = build_distance_matrix(cities)

    print("Міста:", cities)
    print("\nМатриця відстаней:")
    for row in matrix:
        print("  ", [round(d, 2) for d in row])

    # --- Повний перебір ---
    bf_tour, bf_len = solve_brute_force(cities)
    print("\n[Повний перебір]")
    print("  Найкоротший маршрут:", " → ".join(bf_tour + [bf_tour[0]]))
    print(f"  Довжина: {bf_len:.3f}")

    # --- Хелда–Карпа (з трасуванням заповнення таблиці) ---
    print("\n[Хелда–Карпа — покрокове заповнення таблиці]")
    held_karp_traced(matrix, names)

    # --- Хелда–Карпа (чистий результат) ---
    hk_len, hk_path = held_karp(matrix)
    hk_route = [names[i] for i in hk_path]
    print("\n[Хелда–Карпа — результат]")
    print("  Оптимальний шлях (індекси):", hk_path)
    print("  Оптимальний шлях (назви):  ", " → ".join(hk_route))
    print(f"  Довжина: {hk_len:.3f}")

    # --- Звірка ---
    assert abs(bf_len - hk_len) < 1e-9, "Методи дали різні відповіді!"
    print("\n✓ Обидва методи дали однаковий оптимум.")


if __name__ == "__main__":
    main()

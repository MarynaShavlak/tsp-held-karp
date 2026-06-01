"""Метод повного перебору для задачі комівояжера.

Генерує **всі** ``n!`` перестановок міст і обирає маршрут із найменшою сумарною
довжиною (з урахуванням повернення у старт). Метод **гарантовано** знаходить
точний оптимум, але має факторіальну складність ``O(n!)`` і придатний лише для
дуже малих задач (приблизно до 10–12 міст).
"""

from __future__ import annotations

from itertools import permutations
from typing import List, Tuple

from .distance import Cities, tour_length


def solve(cities: Cities) -> Tuple[List[str], float]:
    """Знайти найкоротший замкнений маршрут повним перебором.

    Повертає кортеж ``(маршрут, довжина)``, де ``маршрут`` — список назв міст у
    порядку відвідування (без повторення старту в кінці), а ``довжина`` враховує
    повернення до старту.
    """
    all_tours = permutations(cities.keys())
    best_tour = min(all_tours, key=lambda tour: tour_length(tour, cities))
    return list(best_tour), tour_length(best_tour, cities)


def count_routes(n: int) -> int:
    """Кількість маршрутів, які перебирає метод для ``n`` міст: ``n!``."""
    from math import factorial

    return factorial(n)

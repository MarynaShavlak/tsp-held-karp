"""Геометрія задачі: евклідові відстані, матриця відстаней і довжина маршруту.

Усі відстані рахуються за теоремою Піфагора. Координати міст задаються словником
``{"A": (x, y), ...}``; порядок ключів цього словника визначає порядок рядків і
стовпців матриці відстаней (індекс 0 — перше місто, тобто старт).
"""

from __future__ import annotations

from math import sqrt
from typing import Dict, List, Sequence, Tuple

Point = Tuple[float, float]
Cities = Dict[str, Point]
Matrix = List[List[float]]


def euclidean(first: Point, second: Point) -> float:
    """Пряма (евклідова) відстань між двома точками ``(x, y)``.

    distance = sqrt((x2 - x1)**2 + (y2 - y1)**2)
    """
    return sqrt((first[0] - second[0]) ** 2 + (first[1] - second[1]) ** 2)


def build_distance_matrix(cities: Cities) -> Matrix:
    """Квадратна матриця ``n x n`` з відстанями між усіма парами міст.

    ``matrix[i][j]`` — відстань від міста ``i`` до міста ``j`` у порядку ключів
    ``cities``. Матриця симетрична (``matrix[i][j] == matrix[j][i]``), а на
    діагоналі стоять нулі (відстань міста до самого себе).

    Сенс матриці — порахувати всі відстані **один раз наперед**, щоб алгоритми
    далі брали готові значення за індексами, а не рахували корінь щоразу заново.
    """
    coords = list(cities.values())
    return [[euclidean(source, target) for target in coords] for source in coords]


def tour_length(tour: Sequence[str], cities: Cities) -> float:
    """Довжина **замкненого** маршруту: переїзди між сусідами + повернення додому.

    ``tour`` — послідовність назв міст у порядку відвідування, напр.
    ``("A", "C", "B", "D", "E")``. До суми переїздів між сусідніми містами
    додається зворотний шлях від останнього міста до першого.
    """
    legs = sum(
        euclidean(cities[tour[i]], cities[tour[i + 1]]) for i in range(len(tour) - 1)
    )
    return legs + euclidean(cities[tour[-1]], cities[tour[0]])

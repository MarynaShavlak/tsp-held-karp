"""tsp_held_karp — задача комівояжера: повний перебір vs алгоритм Хелда–Карпа.

Навчально-дослідницький пакет, що порівнює два точні методи розв'язання задачі
комівояжера (TSP) на прикладі п'яти міст:

* :mod:`tsp_held_karp.brute_force` — повний перебір, ``O(n!)``;
* :mod:`tsp_held_karp.held_karp` — динамічне програмування, ``O(n^2 * 2^n)``.

Швидкий старт::

    from tsp_held_karp import DEMO_CITIES, build_distance_matrix, held_karp

    matrix = build_distance_matrix(DEMO_CITIES)
    length, path = held_karp(matrix)
"""

from __future__ import annotations

from .brute_force import solve as solve_brute_force
from .cities import DEMO_CITIES
from .distance import build_distance_matrix, euclidean, tour_length
from .held_karp import held_karp, held_karp_traced

__all__ = [
    "DEMO_CITIES",
    "euclidean",
    "build_distance_matrix",
    "tour_length",
    "solve_brute_force",
    "held_karp",
    "held_karp_traced",
]

__version__ = "1.0.0"

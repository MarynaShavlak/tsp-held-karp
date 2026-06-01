"""Перевірки коректності: обидва методи дають той самий точний оптимум."""

from __future__ import annotations

import math

import pytest

from tsp_held_karp import (
    DEMO_CITIES,
    build_distance_matrix,
    euclidean,
    held_karp,
    solve_brute_force,
    tour_length,
)

# Відомий оптимум для прикладу з п'яти міст.
EXPECTED_LENGTH = 16.746578547999732
EXPECTED_TOUR = ["A", "C", "B", "D", "E"]


def test_euclidean_basic():
    assert euclidean((0, 0), (3, 4)) == pytest.approx(5.0)
    assert euclidean((1, 1), (1, 1)) == 0.0


def test_distance_matrix_properties():
    m = build_distance_matrix(DEMO_CITIES)
    n = len(DEMO_CITIES)
    assert len(m) == n and all(len(row) == n for row in m)
    for i in range(n):
        assert m[i][i] == 0.0                      # нульова діагональ
        for j in range(n):
            assert m[i][j] == pytest.approx(m[j][i])  # симетричність


def test_brute_force_optimum():
    tour, length = solve_brute_force(DEMO_CITIES)
    assert length == pytest.approx(EXPECTED_LENGTH)
    # маршрут може бути записаний з іншого старту/напрямку, тож звіряємо довжину
    assert tour_length(tour, DEMO_CITIES) == pytest.approx(EXPECTED_LENGTH)


def test_held_karp_optimum():
    matrix = build_distance_matrix(DEMO_CITIES)
    length, path = held_karp(matrix)
    names = list(DEMO_CITIES.keys())
    route = [names[i] for i in path]
    assert length == pytest.approx(EXPECTED_LENGTH)
    assert route[0] == "A" and route[-1] == "A"     # замкнений маршрут
    assert route[:-1] == EXPECTED_TOUR


def test_both_methods_agree():
    matrix = build_distance_matrix(DEMO_CITIES)
    _, bf_len = solve_brute_force(DEMO_CITIES)
    hk_len, _ = held_karp(matrix)
    assert math.isclose(bf_len, hk_len, rel_tol=1e-12)


def test_held_karp_triangle():
    """Простий трикутник 3-4-5: периметр = 12."""
    matrix = [
        [0, 3, 4],
        [3, 0, 5],
        [4, 5, 0],
    ]
    length, path = held_karp(matrix)
    assert length == pytest.approx(12.0)
    assert path[0] == 0 and path[-1] == 0

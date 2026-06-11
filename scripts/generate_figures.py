"""Регенерація всіх рисунків README у теку ``images/`` (або ``images/en/``).

Запуск із кореня репозиторію::

    python scripts/generate_figures.py        # українські підписи -> images/
    python scripts/generate_figures.py en     # англійські підписи -> images/en/

Використовує неінтерактивний бекенд matplotlib (``Agg``), тому не потребує
графічного середовища.
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")  # без графічного дисплея

import matplotlib.pyplot as plt  # noqa: E402

# Дозволяє запуск без встановлення пакета: додаємо src/ у шлях пошуку модулів.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from tsp_held_karp import build_distance_matrix  # noqa: E402
from tsp_held_karp import visualization as viz  # noqa: E402
from tsp_held_karp.i18n import set_lang  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# Мова підписів з аргументів CLI: без аргументу — uk, з "en" — англійська.
# Той самий код рисунків; перемикається лише глобальний LANG усередині t().
LANG = "en" if "en" in sys.argv[1:] else "uk"
set_lang(LANG)
IMAGES_DIR = (os.path.join(HERE, "..", "images", "en") if LANG == "en"
              else os.path.join(HERE, "..", "images"))

DPI = 130


def _save(fig, name: str) -> None:
    path = os.path.join(IMAGES_DIR, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print("збережено", name)


def main() -> None:
    os.makedirs(IMAGES_DIR, exist_ok=True)
    matrix = build_distance_matrix(viz.CITIES)

    _save(viz.plot_distance_matrix(viz.CITIES, matrix), "01_distance_matrix.png")
    _save(viz.plot_cities_graph(viz.CITIES), "02_cities_graph.png")
    _save(viz.draw_level(2), "03_level2_base.png")
    _save(viz.draw_level(3), "04_level3.png")
    _save(viz.draw_level(4), "05_level4.png")
    _save(viz.draw_level(5), "06_level5.png")
    _save(viz.draw_closing(), "07_closing.png")
    _save(viz.plot_brute_vs_dp(), "08_brute_vs_dp.png")
    _save(viz.plot_block_reuse(viz.CITIES), "09_block_reuse.png")
    _save(viz.plot_optimal_route(viz.CITIES), "10_optimal_route.png")
    _save(viz.plot_complexity_growth(), "11_complexity_growth.png")

    print("\nГотово — усі рисунки у", os.path.normpath(IMAGES_DIR))


if __name__ == "__main__":
    main()

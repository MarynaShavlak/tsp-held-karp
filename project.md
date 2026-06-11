# Технічна довідка проєкту

**🇺🇦 Українська**  ·  [🇬🇧 English](project.en.md)

Структура репозиторію та команди встановлення/запуску. Навчальний матеріал
(повний розбір обох алгоритмів) — у [README.md](README.md).

## Структура репозиторію

```text
tsp-held-karp/
├── README.md                     # навчальний матеріал — повний розбір дослідження
├── README.en.md                  # англійська версія навчального матеріалу
├── project.md                    # цей файл — структура репозиторію і запуск
├── project.en.md                 # англійська версія цієї довідки
├── LICENSE                       # ліцензія MIT
├── pyproject.toml                # метадані пакета й залежності
├── requirements.txt              # залежності для запуску
├── requirements-dev.txt          # + інструменти розробки (pytest, jupyter)
├── src/
│   └── tsp_held_karp/            # пакет з усім кодом
│       ├── __init__.py           # публічний API пакета
│       ├── cities.py             # координати міст прикладу
│       ├── distance.py           # відстані й матриця відстаней
│       ├── brute_force.py        # розв'язувач повним перебором
│       ├── held_karp.py          # алгоритм Хелда–Карпа (+ трасування)
│       ├── i18n.py               # двомовні підписи рисунків (uk типово / en)
│       └── visualization.py      # усі рисунки (matplotlib)
├── scripts/
│   ├── run_demo.py               # запускає обидва методи й друкує трасування
│   └── generate_figures.py       # регенерує всі рисунки в images/
├── notebooks/
│   └── traveling_salesman_problem.ipynb   # оригінальний дослідницький ноутбук
├── images/                       # згенеровані візуалізації для README (укр. підписи)
│   └── en/                       # ті самі рисунки з англійськими підписами
└── tests/
    └── test_solvers.py           # перевірки: обидва методи дають той самий оптимум
```

## Встановлення і запуск

```bash
# 1. Клонувати репозиторій
git clone https://github.com/<your-username>/tsp-held-karp.git
cd tsp-held-karp

# 2. (Рекомендовано) віртуальне середовище
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Залежності
pip install -r requirements.txt

# (Опційно) встановити як пакет, щоб імпортувати tsp_held_karp звідусіль
pip install -e .

# 4. Демонстрація обох алгоритмів із покроковим трасуванням
python scripts/run_demo.py

# 5. Регенерувати всі рисунки в images/
python scripts/generate_figures.py
python scripts/generate_figures.py en   # англійські підписи -> images/en/

# 6. Тести
pip install pytest
pytest
```

> Скрипти в `scripts/` самі додають `src/` у шлях пошуку, тож працюють і без
> кроку `pip install -e .`. Установлення пакета потрібне лише для імпорту
> `tsp_held_karp` у власному коді поза репозиторієм.

Мінімальний приклад використання як бібліотеки:

```python
from tsp_held_karp import DEMO_CITIES, build_distance_matrix, held_karp

matrix = build_distance_matrix(DEMO_CITIES)
length, path = held_karp(matrix)
names = list(DEMO_CITIES)
print(length, [names[i] for i in path])   # 16.75... ['A', 'C', 'B', 'D', 'E', 'A']
```

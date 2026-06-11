# Project technical reference

[🇺🇦 Українська](project.md)  ·  **🇬🇧 English**

Repository structure and install/run commands. The educational material
(the full walkthrough of both algorithms) is in [README.en.md](README.en.md).

## Repository structure

```text
tsp-held-karp/
├── README.md                     # educational material — full walkthrough (Ukrainian)
├── README.en.md                  # English version of the educational material
├── project.md                    # technical reference (Ukrainian)
├── project.en.md                 # this file — repository structure and running
├── LICENSE                       # MIT license
├── pyproject.toml                # package metadata and dependencies
├── requirements.txt              # runtime dependencies
├── requirements-dev.txt          # development tools: pytest, jupyter
├── src/
│   └── tsp_held_karp/            # package with all source code
│       ├── __init__.py           # public package API
│       ├── cities.py             # example city coordinates
│       ├── distance.py           # distances and distance matrix
│       ├── brute_force.py        # brute-force solver
│       ├── held_karp.py          # Held–Karp algorithm with tracing
│       ├── i18n.py               # bilingual figure captions (uk default / en)
│       └── visualization.py      # all matplotlib figures
├── scripts/
│   ├── run_demo.py               # runs both methods and prints the trace
│   └── generate_figures.py       # regenerates all figures in images/
├── notebooks/
│   └── traveling_salesman_problem.ipynb   # original research notebook
├── images/                       # generated README visualizations (Ukrainian captions)
│   └── en/                       # the same figures with English captions
└── tests/
    └── test_solvers.py           # tests: both methods return the same optimum
```

## Installation and running

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/tsp-held-karp.git
cd tsp-held-karp

# 2. Create a virtual environment, recommended
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# Optional: install as an editable package so tsp_held_karp can be imported anywhere
pip install -e .

# 4. Run the demo with both algorithms and step-by-step tracing
python scripts/run_demo.py

# 5. Regenerate all figures in images/
python scripts/generate_figures.py
python scripts/generate_figures.py en   # English captions -> images/en/

# 6. Run tests
pip install pytest
pytest
```

> The scripts in `scripts/` add `src/` to the import path automatically, so they work even without `pip install -e .`. Editable installation is needed only if you want to import `tsp_held_karp` from your own code outside the repository.

A minimal example of using the project as a library:

```python
from tsp_held_karp import DEMO_CITIES, build_distance_matrix, held_karp

matrix = build_distance_matrix(DEMO_CITIES)
length, path = held_karp(matrix)
names = list(DEMO_CITIES)
print(length, [names[i] for i in path])   # 16.75... ['A', 'C', 'B', 'D', 'E', 'A']
```

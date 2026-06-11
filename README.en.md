# Traveling Salesman Problem: Brute Force vs Held–Karp Algorithm

[🇺🇦 Українська](README.md)  ·  **🇬🇧 English**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

An educational and research-oriented project that solves the **Traveling Salesman Problem** (TSP) using two **exact** methods and compares them in detail on an example with five cities:

- **Brute-force search** — generates all `n!` possible routes. It is simple and guaranteed to be exact, but factorially slow: `O(n!)`.
- **Held–Karp algorithm** — dynamic programming with memoization of subproblems. It finds the same exact optimum, but the complexity decreases to `O(n² · 2ⁿ)`.

The main focus is on **step-by-step visualizations**: the distance matrix, level-by-level filling of the dynamic-programming table, reuse of already computed blocks, and complexity comparison. All figures are reproducible from the code in this repository.

> **Example result:** both methods return the same optimal route:
> **A → C → B → D → E → A**, with length ≈ **16.75**.

> 🛠️ The repository structure, installation, and run commands live in a separate
> technical reference — [project.en.md](project.en.md).

## Contents

- [Part 1. Brute-force method](#brute-force)
- [Part 2. Held–Karp algorithm](#held-karp)
- [Step-by-step visualization by levels](#levels)
- [Why Held–Karp is faster than brute force](#why-faster)
- [Complexity and conclusions](#complexity)

---

<a id="brute-force"></a>

# Traveling Salesman Problem — brute-force method

The salesman must visit five cities exactly once and return home. The goal is to find the shortest route. The brute-force method generates **all** possible routes and chooses the route with the smallest total distance.

```python
from itertools import permutations
from math import sqrt

# Coordinates of five cities
cities = {"A": (0, 0), "B": (1, 5), "C": (2, 2), "D": (3, 3), "E": (5, 1)}
```

## Distance between two cities

The distance is calculated using the Pythagorean theorem. If city 1 has coordinates $(x_1, y_1)$ and city 2 has coordinates $(x_2, y_2)$, then:

$$ distance = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} $$

```python
# Distance between two cities by their names
def distance(first_city_name, second_city_name):
    x1, y1 = cities[first_city_name]
    x2, y2 = cities[second_city_name]
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
```

## Total route length

We add the distances between all neighboring cities in the route and then add the return distance from the last city back to the starting city.

```python
# Total route distance, including return to the starting point
def total_distance_with_return(tour):
    return sum(
        distance(tour[i], tour[i + 1]) for i in range(len(tour) - 1)
    ) + distance(tour[-1], tour[0])
```

## How `total_distance_with_return` works

The function receives one argument, `tour`, which is the sequence of city names in the order they are visited. Example: `('A', 'C', 'B', 'D', 'E')`.

It returns the total length of a **closed** route: all moves between neighboring cities plus the return from the last city to the first one. The expression consists of two parts that are added together.

### Part 1 — moves between neighboring cities

```python
sum(distance(tour[i], tour[i + 1]) for i in range(len(tour) - 1))
```

- `range(len(tour) - 1)` gives the indices `0, 1, 2, 3` for five cities. We use `-1` because we build **neighboring pairs** `(tour[i], tour[i + 1])`; for the last city there is no next city in the list.
- At every step, `distance(tour[i], tour[i + 1])` calculates the distance between the current city and the next city. This is a **generator expression**: it produces distances one by one.
- `sum(...)` adds all these distances into one number.

For the route `('A', 'C', 'B', 'D', 'E')`, this means the moves A→C, C→B, B→D, and D→E: four segments connecting five cities.

### Part 2 — returning home

```python
distance(tour[-1], tour[0])
```

- `tour[-1]` is the last city in the route, `E`. A negative index counts from the end.
- `tour[0]` is the first city, the starting point `A`.
- This is the return distance E→A, which closes the cycle.

Without this part we would calculate only the “outgoing” path. But in TSP, the salesman must return home, so the return edge is part of the total route length.

```python
# Expanded version of the same logic — to see every step separately.
# Requires cities and distance to be defined in previous cells.
tour = ('A', 'C', 'B', 'D', 'E')

total = 0

# Part 1: moves between neighboring cities
for i in range(len(tour) - 1):
    leg = distance(tour[i], tour[i + 1])
    print(f"{tour[i]} -> {tour[i + 1]}: {leg:.3f}")
    total += leg

# Part 2: return from the last city to the first one
back = distance(tour[-1], tour[0])
print(f"{tour[-1]} -> {tour[0]}: {back:.3f}  (return home)")
total += back

print(f"\nTotal distance: {total:.3f}")
```

```text
A -> C: 2.828
C -> B: 3.162
B -> D: 2.828
D -> E: 2.828
E -> A: 5.099  (return home)

Total distance: 16.747
```

## Finding the shortest route

`permutations` generates all possible visiting orders. The `min` function chooses the route with the smallest total distance.

```python
# All possible routes
all_tours = permutations(cities.keys())

# Route with the smallest total distance
shortest_tour = min(all_tours, key=total_distance_with_return)

# Length of this route including the return edge
shortest_distance_with_return = total_distance_with_return(shortest_tour)

print(shortest_tour, shortest_distance_with_return)
```

```text
('A', 'C', 'B', 'D', 'E') 16.746578547999732
```

## Step-by-step breakdown of the shortest-route search

### Step 1 — generate all routes

```python
all_tours = permutations(cities.keys())
```

- `cities.keys()` returns the city names: `'A', 'B', 'C', 'D', 'E'`.
- `permutations(...)` from `itertools` creates **all possible orders** of visiting these cities. For five cities, this is $5! = 120$ routes.
- Each route is a tuple, for example `('A', 'B', 'C', 'D', 'E')`, `('A', 'B', 'C', 'E', 'D')`, and so on.
- `permutations` returns an **iterator**. It is lazy and does not store all 120 routes in memory at once. Important: the iterator is one-time-use. Once `min` consumes it, it becomes empty.

### Step 2 — choose the shortest route

```python
shortest_tour = min(all_tours, key=total_distance_with_return)
```

This is the key line. `min` finds the smallest element, but it does not compare routes directly. Instead, it compares the values returned by the function passed as `key`:

- for each route, `min` calls `total_distance_with_return(route)` and receives its length;
- then it compares those numeric lengths and keeps the route with the smallest one.

Notice that the function is passed to `key` **without parentheses**: `key=total_distance_with_return`, not `key=total_distance_with_return()`. We pass the function itself, and `min` calls it as many times as needed.

### Step 3 — get the length of the winner

```python
shortest_distance_with_return = total_distance_with_return(shortest_tour)
```

`min` returns only the route, not its length. Therefore, we call the function once more on the shortest route to obtain the numeric distance.

### Step 4 — print the result

```python
print(shortest_tour, shortest_distance_with_return)
```

Output:

```text
('A', 'C', 'B', 'D', 'E') 16.746578547999732
```

> Note: among the 120 permutations, many routes are essentially the same cycle, just started at another city or traversed in the reverse direction. Brute force does not remove these duplicates. It checks all 120 routes honestly, which is why it becomes too slow when the number of cities grows.

```python
# What exactly does this code iterate over? Let us inspect it.
# We create a list, not an iterator, so we can traverse it several times.
all_tours = list(permutations(cities.keys()))

print("Number of cities:", len(cities))                  # 5
print("Number of routes (5!):", len(all_tours))          # 120
print()

# First 3 routes and their lengths
print("Example routes:")
for tour in all_tours[:3]:
    print(" ", tour, "->", round(total_distance_with_return(tour), 3))
print()

# What min(..., key=...) does internally:
best = None
best_len = None
for tour in all_tours:
    length = total_distance_with_return(tour)
    if best_len is None or length < best_len:
        best = tour
        best_len = length

print("Shortest route:", best)
print("Its length:", round(best_len, 3))
```

```text
Number of cities: 5
Number of routes (5!): 120

Example routes:
  ('A', 'B', 'C', 'D', 'E') -> 17.603
  ('A', 'B', 'C', 'E', 'D') -> 18.495
  ('A', 'B', 'D', 'C', 'E') -> 17.603

Shortest route: ('A', 'C', 'B', 'D', 'E')
Its length: 16.747
```

## Result

Shortest route: **A → C → B → D → E → A**, with total distance ≈ **16.75** units.

The time complexity of the method is factorial, $O(n!)$: for five cities it is 120 permutations, while for ten cities it is already 3,628,800. Therefore, the method becomes impractical for a large number of cities.

## Conclusion: time complexity of brute force

The brute-force method **guarantees the exact optimal route** because it checks every possible option. The price for this accuracy is **factorial complexity $O(n!)$**.

The algorithm generates all city permutations, $n!$ of them, and calculates the length of each. The number of computations grows explosively: adding just one city multiplies the amount of work by the new value of $n$.

Numerically:

- 5 cities → $5! = 120$ routes, instant.
- 10 cities → $10! = 3\,628\,800$ routes, seconds.
- 15 cities → more than $1.3$ trillion routes, unrealistically long.
- 20 cities → about $2.4 \times 10^{18}$ routes, practically impossible.

Because of that, brute force is suitable only for **very small problems**, roughly up to 10–12 cities. For larger cases, more efficient approaches are needed: dynamic programming, such as the Held–Karp algorithm with $O(n^2 \cdot 2^n)$ complexity, for medium-sized tasks, or heuristic and metaheuristic methods, such as nearest neighbor, genetic algorithms, and ant colony algorithms, for large tasks. They do not always guarantee the perfect route, but they provide good results in acceptable time.

<a id="held-karp"></a>

# Traveling Salesman Problem — Held–Karp algorithm

## Main idea

The Held–Karp algorithm solves the Traveling Salesman Problem using **dynamic programming**. Instead of checking all $n!$ routes, it splits the problem into subproblems and reuses their solutions.

Each subproblem asks: *“What is the shortest path that starts at the start city, visits exactly a given subset of cities, and ends in city $j$?”* Answers to these subproblems are **stored** through memoization and then used as building blocks for larger subsets.

The method is based on **optimal substructure**: the shortest path through a large subset of cities is built from shortest paths through smaller subsets plus one final move. This is what allows the algorithm not to recompute the same thing many times.

## Step-by-step work

1. **Base.** For every city $i$, store the distance from the start to that city. This is the path through the subset $\{start, i\}$.
2. **Grow subsets** by size: first subsets of 3 cities, then 4, and so on.
3. For each subset $S$ and final city $j$, take the minimum over all possible previous cities $k$:

   $$ dp[S][j] = \min_{k \in S \setminus \{j\}} \big( dp[S \setminus \{j\}][k] + dist(k, j) \big) $$

4. When $S$ contains **all cities**, we have the shortest paths that visit everything and end in each city $j$, but without returning to the start yet.
5. **Close the route.** Add the distance from the last city back to the start for each such path and take the smallest total.

```python
from math import sqrt
from itertools import combinations

# City coordinates, same as in brute force
cities = {"A": (0, 0), "B": (1, 5), "C": (2, 2), "D": (3, 3), "E": (5, 1)}

# Euclidean distance between two points
def calculate_distance(coord1, coord2):
    return sqrt((coord1[0] - coord2[0]) ** 2 + (coord1[1] - coord2[1]) ** 2)

# Distance matrix: distance_matrix[i][j] is the distance from city i to city j
distance_matrix = []
for source in cities.values():
    row = [calculate_distance(source, target) for target in cities.values()]
    distance_matrix.append(row)

# Inspect the matrix
for row in distance_matrix:
    print([round(d, 2) for d in row])
```

```text
[0.0, 5.1, 2.83, 4.24, 5.1]
[5.1, 0.0, 3.16, 2.83, 5.66]
[2.83, 3.16, 0.0, 1.41, 3.16]
[4.24, 2.83, 1.41, 0.0, 2.83]
[5.1, 5.66, 3.16, 2.83, 0.0]
```

## What the distance matrix means and why it is needed

The distance matrix is a square $n \times n$ table. In this example it is $5 \times 5$ because there are five cities. It contains the distances between all pairs of cities, calculated in advance.

### What each number means

The number in row $i$ and column $j$ is the distance **from city $i$ to city $j$**. Rows and columns correspond to cities in the order A, B, C, D, E, with indices 0–4. Examples:

- `distance_matrix[0][1] = 5.10` — distance from **A to B**.
- `distance_matrix[2][3] = 1.41` — distance from **C to D**, the closest pair.
- `distance_matrix[1][4] = 5.66` — distance from **B to E**, one of the longest distances.

Each value is the **Euclidean straight-line distance** between two coordinate pairs, calculated using the Pythagorean theorem.

### Two important properties

- **Zero diagonal:** `distance_matrix[i][i] = 0`, because the distance from a city to itself is zero.
- **Symmetry:** `distance_matrix[i][j] = distance_matrix[j][i]`, because the distance from A to B is the same as from B to A.

### Why the matrix is useful

Held–Karp repeatedly needs distances between pairs of cities inside nested loops. Recomputing square roots each time would be slow and unnecessary. Therefore, all distances are calculated **once in advance** and stored in the matrix. The algorithm then works with city indices and retrieves `distance_matrix[i][j]` instantly.

<details>
<summary>Figure code: distance-matrix heatmap</summary>

```python
import matplotlib.pyplot as plt
import numpy as np

names = list(cities.keys())
M = np.array(distance_matrix)

fig, ax = plt.subplots(figsize=(6.5, 5.5))
im = ax.imshow(M, cmap='Blues')  # color = distance value

ax.set_xticks(range(len(names))); ax.set_xticklabels(names)
ax.set_yticks(range(len(names))); ax.set_yticklabels(names)
ax.set_xlabel('To city'); ax.set_ylabel('From city')

# Write the value inside each cell
for i in range(len(names)):
    for j in range(len(names)):
        val = M[i, j]
        color = 'white' if val > M.max() * 0.6 else '#0C447C'
        ax.text(j, i, f'{val:.2f}', ha='center', va='center', color=color)

ax.set_title('Distance matrix between cities')
fig.colorbar(im, label='Distance')
plt.tight_layout()
plt.show()
```

</details>

![Heatmap of the distance matrix between cities.](images/en/01_distance_matrix.png)

*Heatmap of the distance matrix between cities.*

<details>
<summary>Figure code: city graph</summary>

```python
names = list(cities.keys())

fig, ax = plt.subplots(figsize=(7, 6))

# Edge between every pair of cities, with distance label
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        x1, y1 = cities[a]; x2, y2 = cities[b]
        ax.plot([x1, x2], [y1, y2], color='#B5D4F4', lw=1, zorder=1)
        # middle of the edge + a small offset, so the label does not overlap the city
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = sqrt(dx * dx + dy * dy)
        ox, oy = (-dy / L) * 0.22, (dx / L) * 0.22
        d = calculate_distance(cities[a], cities[b])
        ax.text(mx + ox, my + oy, f'{d:.2f}', fontsize=8, color='#185FA5',
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85),
                zorder=2)

# Cities
for name, (x, y) in cities.items():
    ax.scatter(x, y, s=600, color='#4F86C6', zorder=3, edgecolors='white', linewidths=2)
    ax.text(x, y, name, color='white', ha='center', va='center',
            fontsize=14, fontweight='bold', zorder=4)

ax.set_title('Distances between all pairs of cities')
ax.set_xlabel('X'); ax.set_ylabel('Y')
ax.grid(True, alpha=0.3); ax.set_aspect('equal')
plt.tight_layout()
plt.show()
```

</details>

![All five cities and distances between each pair.](images/en/02_cities_graph.png)

*All five cities and distances between each pair.*

# Main algorithm code

```python
def held_karp(distance_matrix):
    n = len(distance_matrix)  # number of cities

    # dp is the dynamic-programming table.
    # Key: (subset of cities as frozenset, last city in this subset).
    # Value: (minimum distance from the start to this city through the subset,
    #         the path itself as a list of indices).

    # --- BASE ---
    # Subsets of two cities {start(0), i}: path 0 -> i.
    dp = {(frozenset([0, i]), i): (distance_matrix[0][i], [0, i]) for i in range(1, n)}
    # Distance from the start to itself is 0.
    dp[(frozenset([0]), 0)] = (0, [0])

    # --- GROW SUBSETS by size r ---
    for r in range(2, n + 1):
        # All subsets of r non-start cities selected from 1..n-1
        for subset in combinations(range(1, n), r):
            subset = frozenset(subset) | frozenset([0])  # add the start city

            # Try to make every city in the subset the final city
            for next_city in subset:
                if next_city == 0:
                    continue  # the start cannot be the final city of an intermediate path

                # Subset without the final city; its solution is already known
                prev_subset = subset - frozenset([next_city])

                # Shortest path to next_city = best option among all possible previous cities
                dp[(subset, next_city)] = min(
                    (
                        dp[(prev_subset, last_city)][0] + distance_matrix[last_city][next_city],
                        dp[(prev_subset, last_city)][1] + [next_city],
                    )
                    for last_city in prev_subset
                    if last_city != 0
                )

    # --- CLOSE THE ROUTE ---
    # Add the return to the start city to each full path, then take the minimum.
    all_cities = frozenset(range(n))
    result = min(
        (
            dp[(all_cities, last_city)][0] + distance_matrix[last_city][0],
            dp[(all_cities, last_city)][1] + [0],
        )
        for last_city in range(1, n)
    )
    return result  # (minimum distance, optimal path as indices)
```

## Essence of the `held_karp` function

The function finds the **exact** shortest route using dynamic programming. Its idea is not to iterate over all $n!$ routes, but to solve small subproblems, store them, and combine them into larger ones.

### What the `dp` table stores

`dp` is a dictionary:

- **Key** — a pair `(subset of cities, last city)`. The subset is a `frozenset` of indices because a normal `set` cannot be used as a dictionary key.
- **Value** — a pair `(minimum distance from the start to this last city through this subset, path as a list of indices)`.

In other words, `dp[(S, j)]` answers the question: *“What is the shortest path that starts at 0, visits exactly the cities in subset $S$, and ends in city $j$?”*

### Recurrence relation — the heart of the function

$$ dp[S][j] = \min_{\substack{k \in S \\ k \ne 0,\, k \ne j}} \big( dp[S \setminus \{j\}][k] + dist(k, j) \big) $$

In words: to reach $j$ through subset $S$, we try every possible **previous** city $k$, take the already-known shortest path to $k$ through $S$ without $j$, and add the move $k \to j$. Among all options, we keep the cheapest one. This is exactly what the built-in `min` does.

Each candidate is a tuple `(cost, path)`. `min` compares tuples by the first element, so it immediately returns both the smallest distance and the corresponding path.

## Why `frozenset` is used

In the `dp` table, the key is a pair `(subset of cities, last city)`, for example `(frozenset([0, 2, 3]), 1)`. The subset must be represented as a `frozenset` for two reasons.

### 1. Dictionary keys must be hashable

Dictionary keys and set elements must be **immutable / hashable**. A normal `set` is mutable, so it cannot be hashed and cannot be used as a key. Trying to do so raises `TypeError: unhashable type: 'set'`.

`frozenset` is an immutable version of a set, and it is hashable, so it can safely be used as a dictionary key.

### 2. We need set semantics, not sequence semantics

A subset of cities is an **unordered collection**: `{A, C, D}` is the same subset regardless of how it is written. `frozenset` provides exactly this behavior:

`frozenset([0, 2, 3]) == frozenset([3, 2, 0])` is `True`, and the hash is the same.

If we used tuples instead, `(0, 2, 3)` and `(3, 2, 0)` would be different keys, even though they describe the same subset. The algorithm would store duplicates and lose the main benefit of memoization.

### Bonus: convenient set operations

`frozenset` supports the set operations used directly by `held_karp`:

- `subset | frozenset([0])` — add the start city to the subset.
- `subset - frozenset([next_city])` — remove the final city from the subset.

Summary: we need a collection that **ignores order**, **removes duplicates**, and **can be used as a dictionary key**. `frozenset` is exactly that.

```python
# 1) A normal set CANNOT be a dictionary key
try:
    d = {set([0, 1]): "x"}
except TypeError as e:
    print("set as a key ->", e)

# 2) frozenset can be a key
print("frozenset as a key ->", {frozenset([0, 1]): "ok"})

# 3) Order does not matter: the same subset is the same key
a = frozenset([0, 1, 2])
b = frozenset([2, 1, 0])
print("frozenset([0,1,2]) == frozenset([2,1,0]) ->", a == b)
print("same hash ->", hash(a) == hash(b))

# 4) Tuples would be interpreted as DIFFERENT keys
print("(0,1,2) == (2,1,0) ->", (0, 1, 2) == (2, 1, 0))

# 5) Set operations used by held_karp
subset = frozenset([0, 1, 2])
print("subset | {3} ->", subset | frozenset([3]))
print("subset - {1} ->", subset - frozenset([1]))
```

```text
set as a key -> unhashable type: 'set'
frozenset as a key -> {frozenset({0, 1}): 'ok'}
frozenset([0,1,2]) == frozenset([2,1,0]) -> True
same hash -> True
(0,1,2) == (2,1,0) -> False
subset | {3} -> frozenset({0, 1, 2, 3})
subset - {1} -> frozenset({0, 2})
```

## Step-by-step work

The function works in three phases.

**1. Base.** For every city $i$, store the direct path from the start:
`dp[({0, i}, i)] = (dist(0, i), [0, i])`. Separately, `dp[({0}, 0)] = (0, [0])`, meaning the start city to itself has distance 0.

**2. Growth.** The outer loop `for r` takes larger and larger subsets: first with 3 cities, then 4, and so on. For each subset $S$ and every possible final city `next_city`, the recurrence relation is applied. We look at the smaller subset `prev_subset = S \ {next_city}`. Its solutions have already been calculated on the previous level. Then we choose the best previous city.

**3. Closing.** When $S$ contains all cities, we have shortest paths that end in every city, but **without the return home**. The final `min` adds the distance back to the start, `dist(last, 0)`, and chooses the smallest total route.

The next traced version runs the same logic but prints how `dp` is filled at each level.

## Main idea on our five cities

Start: **A (0, 0)**. Other cities: B (1, 5), C (2, 2), D (3, 3), E (5, 1). Instead of iterating over all 24 routes starting from A, we build the answer from ready-made blocks: first find shortest paths through small city sets, store them, and then combine them into larger paths. Each block is computed only once.

1. **Base.** Store the direct distance from A to every city: B — 5.10, C — 2.83, D — 4.24, E — 5.10.
2. **Grow.** Find shortest paths through **3 cities**, then **4 cities**, then **all 5 cities**, each time using already computed shorter paths.
3. **One cell example.** The shortest path through `{A, C, B}` ending in B can only have C before B. So we take A→C (2.83) and add C→B (3.16), giving **5.99**. Where several candidates exist, we take the cheapest one. For example, for `{A, B, C, D}` ending in D:
   - through B: A→C→B (5.99) + B→D (2.83) = **8.82**;
   - through C: A→B→C (8.26) + C→D (1.41) = 9.68.

   The minimum is **8.82**, so the path is A→C→B→D.
4. **All cities.** When the subset contains all five cities, we have shortest paths that visit all cities and end in B/C/D/E, still without return. For example, ending in E gives A→C→B→D→E = **11.65**.
5. **Close.** Add the return to A. Ending in E gives 11.65 + E→A (5.10) = **16.75**, which is the optimal tour **A → C → B → D → E → A**.

<details>
<summary>Code for traced Held–Karp</summary>

```python
def held_karp_traced(distance_matrix, names):
    n = len(distance_matrix)
    dp = {(frozenset([0, i]), i): (distance_matrix[0][i], [0, i]) for i in range(1, n)}
    dp[(frozenset([0]), 0)] = (0, [0])

    R = "\033[0m"; B = "\033[1m"; DIM = "\033[2m"
    HEAD = "\033[1m\033[96m"
    SET  = "\033[1m"
    END  = "\033[1m\033[95m"
    COST = "\033[1m\033[92m"
    BLK  = "\033[94m"
    EDG  = "\033[33m"
    PATH = "\033[36m"
    WIN  = "\033[1m\033[92m"

    def fmt(path):
        return " → ".join(names[i] for i in path)

    def fmt_set(s):
        return "{" + ", ".join(sorted(names[i] for i in s)) + "}"

    print(f"{DIM}Hint:{R} cost = ({BLK}ready block{R} + {EDG}new edge{R}); path format A→…→end.")
    print(f"{HEAD}=== BASE: subsets of 2 cities ==={R}")
    for (s, last), (cost, path) in dp.items():
        if len(s) == 2:
            print(f"  {SET}{fmt_set(s)}{R}, end {END}{names[last]}{R}: "
                  f"{COST}{cost:>5.2f}{R} {DIM}(direct edge {names[0]}→{names[last]}){R}   {PATH}{fmt(path)}{R}")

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
            print(f"\n{HEAD}=== LEVEL: subsets of {r + 1} cities ==={R}")
            for (s, last) in new_entries:
                cost, path = dp[(s, last)]
                prev_last = path[-2]
                block = dp[(s - frozenset([last]), prev_last)][0]
                edge = distance_matrix[prev_last][last]
                print(f"  {SET}{fmt_set(s)}{R}, end {END}{names[last]}{R}: "
                      f"{COST}{cost:>5.2f}{R} {DIM}(= {R}{BLK}{block:>5.2f}{R} {DIM}+{R} {EDG}{edge:.2f}{R}{DIM}){R}   "
                      f"{PATH}{fmt(path)}{R}")

    all_cities = frozenset(range(n))
    result = min(
        (dp[(all_cities, last)][0] + distance_matrix[last][0],
         dp[(all_cities, last)][1] + [0])
        for last in range(1, n)
    )
    best_last = result[1][-2]
    l5 = dp[(all_cities, best_last)][0]
    ret = distance_matrix[best_last][0]
    print(f"\n{HEAD}=== CLOSE THE ROUTE: return to {names[0]} ==={R}")
    print(f"  {B}Optimal:{R} {WIN}{result[0]:.2f}{R} "
          f"{DIM}(= {R}{BLK}{l5:.2f}{R} {DIM}level {n} path +{R} {EDG}{ret:.2f}{R} {DIM}edge {names[best_last]}→{names[0]}){R}   "
          f"{WIN}{fmt(result[1])}{R}")
    return result

names = list(cities.keys())
held_karp_traced(distance_matrix, names)
```

</details>

```text
Hint: cost = (ready block + new edge); path format A→…→end.
=== BASE: subsets of 2 cities ===
  {A, B}, end B:  5.10 (direct edge A→B)   A → B
  {A, C}, end C:  2.83 (direct edge A→C)   A → C
  {A, D}, end D:  4.24 (direct edge A→D)   A → D
  {A, E}, end E:  5.10 (direct edge A→E)   A → E

=== LEVEL: subsets of 3 cities ===
  {A, B, C}, end B:  5.99 (=  2.83 + 3.16)   A → C → B
  {A, B, C}, end C:  8.26 (=  5.10 + 3.16)   A → B → C
  {A, B, D}, end B:  7.07 (=  4.24 + 2.83)   A → D → B
  {A, B, D}, end D:  7.93 (=  5.10 + 2.83)   A → B → D
  {A, B, E}, end B: 10.76 (=  5.10 + 5.66)   A → E → B
  {A, B, E}, end E: 10.76 (=  5.10 + 5.66)   A → B → E
  {A, C, D}, end C:  5.66 (=  4.24 + 1.41)   A → D → C
  {A, C, D}, end D:  4.24 (=  2.83 + 1.41)   A → C → D
  {A, C, E}, end C:  8.26 (=  5.10 + 3.16)   A → E → C
  {A, C, E}, end E:  5.99 (=  2.83 + 3.16)   A → C → E
  {A, D, E}, end D:  7.93 (=  5.10 + 2.83)   A → E → D
  {A, D, E}, end E:  7.07 (=  4.24 + 2.83)   A → D → E

=== LEVEL: subsets of 4 cities ===
  {A, B, C, D}, end B:  7.07 (=  4.24 + 2.83)   A → C → D → B
  {A, B, C, D}, end C:  9.34 (=  7.93 + 1.41)   A → B → D → C
  {A, B, C, D}, end D:  8.82 (=  5.99 + 2.83)   A → C → B → D
  {A, B, C, E}, end B: 11.42 (=  8.26 + 3.16)   A → E → C → B
  {A, B, C, E}, end C: 13.92 (= 10.76 + 3.16)   A → B → E → C
  {A, B, C, E}, end E: 11.42 (=  8.26 + 3.16)   A → B → C → E
  {A, B, D, E}, end B: 10.76 (=  7.93 + 2.83)   A → E → D → B
  {A, B, D, E}, end D: 13.58 (= 10.76 + 2.83)   A → B → E → D
  {A, B, D, E}, end E: 10.76 (=  7.93 + 2.83)   A → B → D → E
  {A, C, D, E}, end C:  9.34 (=  7.93 + 1.41)   A → E → D → C
  {A, C, D, E}, end D:  8.82 (=  5.99 + 2.83)   A → C → E → D
  {A, C, D, E}, end E:  7.07 (=  4.24 + 2.83)   A → C → D → E

=== LEVEL: subsets of 5 cities ===
  {A, B, C, D, E}, end B: 11.65 (=  8.82 + 2.83)   A → C → E → D → B
  {A, B, C, D, E}, end C: 13.92 (= 10.76 + 3.16)   A → B → D → E → C
  {A, B, C, D, E}, end D: 14.25 (= 11.42 + 2.83)   A → B → C → E → D
  {A, B, C, D, E}, end E: 11.65 (=  8.82 + 2.83)   A → C → B → D → E

=== CLOSE THE ROUTE: return to A ===
  Optimal: 16.75 (= 11.65 level 5 path + 5.10 edge E→A)   A → C → B → D → E → A
(16.746578547999732, [0, 2, 1, 3, 4, 0])
```

## How `held_karp` works step by step

The algorithm solves the problem bottom-up: from the smallest subproblems to the full route. The main rule is simple: every new value equals **a ready block from the previous level plus one move**, and among several options the smallest one is kept.

- **Base, level 2.** The smallest subproblem is reaching one city from A. There is nothing to choose: the shortest path is the direct edge. These values become the foundation.
- **Level 3.** If the route has three cities and ends, for example, in B, then only one city can stand before B. There is only one candidate. For every triple, the algorithm stores the best path for each possible final city because we do not know in advance which one will be needed later.
- **Level 4 — the key moment.** Once there are four cities, the final city may have two possible predecessors. Here `min` starts doing real selection: try each predecessor, using the already computed smaller subproblem, and keep the cheaper one.
- **Level 5.** Same logic, but now there are three candidates.
- **Closing.** After level 5, we have shortest paths through all cities, but they are one-way paths. Add the return to A and take the smallest total. Several variants may give the same 16.75 because they are the same cycle traversed in opposite directions.
- **Result:** A → C → B → D → E → A, length ≈ 16.75, the same optimum as brute force.

<details>
<summary>Shared visualization helpers</summary>

```python
# ============================================================================
# SHARED HELPERS FOR ALL HELD–KARP VISUALIZATIONS
# Defined ONCE here. All later cells only call these functions,
# so there are no repeated color or drawing definitions below.
# Requires: cities and calculate_distance (distance-matrix cell),
#           sqrt (math) and plt (matplotlib) from the cells above.
# ============================================================================

# --- Palette ---
CITY_FILL = {'A': '#5F5E5A', 'B': '#854F0B', 'C': '#0C447C', 'D': '#3B6D11', 'E': '#A32D2D'}
ADDED     = '#D85A30'              # coral edge added at the current step

# --- Distance between two cities by their names ---
def _dist(a, b):
    return calculate_distance(cities[a], cities[b])

# --- Low-level figure elements ---
def _label_edge(ax, a, b, color, fs=8):  # distance label on a STRAIGHT edge, offset away from the cities
    x1, y1 = cities[a]; x2, y2 = cities[b]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1; L = sqrt(dx * dx + dy * dy)
    ox, oy = (-dy / L) * 0.22, (dx / L) * 0.22
    ax.text(mx + ox, my + oy, f'{_dist(a, b):.2f}', fontsize=fs, color=color,
            ha='center', va='center', zorder=5,
            bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.85))

def _cities(ax, active, scale=1.0):           # cities: active — bright, the rest — pale
    for nm, (x, y) in cities.items():
        on = nm in active
        ax.scatter(x, y, s=(480 if on else 170) * scale, color=CITY_FILL[nm] if on else '#D3D1C7',
                   zorder=3, edgecolors='white', linewidths=1.5)
        ax.text(x, y, nm, color='white' if on else '#888780', ha='center', va='center',
                fontsize=(12 if on else 9) * scale, fontweight='bold', zorder=4)
    ax.set_aspect('equal'); ax.grid(True, alpha=0.25)
    ax.set_xlim(-0.6, 5.6); ax.set_ylim(-0.6, 5.6)

# --- High-level route drawers ---
def draw_route(ax, route, color, title, active=None, lw=2, labels=True, scale=1.0, label_fs=8):
    # straight route arrows; labels=False — no distance labels on the edges
    active = active if active is not None else route
    for a, b in zip(route, route[1:]):
        x1, y1 = cities[a]; x2, y2 = cities[b]
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='-|>', color=color, lw=lw, shrinkA=15, shrinkB=15), zorder=2)
        if labels:
            _label_edge(ax, a, b, color, label_fs)
    _cities(ax, active, scale)
    ax.set_title(title, fontsize=11)

def draw_block_route(ax, route, rad=0.18, label_final=True, lw_final=2.7, lw_block=1.9, scale=1.0, label_fs=8):
    # block (color = color of the second-to-last city) + final coral edge to the end
    pred = route[-2]; bcol = CITY_FILL[pred]; n = len(route)
    for i, (a, b) in enumerate(zip(route, route[1:])):
        final = (i == n - 2)                       # the last edge → the end city
        col = ADDED if final else bcol
        lw = lw_final if final else lw_block
        x1, y1 = cities[a]; x2, y2 = cities[b]
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='-|>', color=col, lw=lw, shrinkA=14, shrinkB=14,
                                    connectionstyle=f'arc3,rad={rad}'), zorder=2)
        if final and not label_final:              # final edge without a label (value shown in the title)
            continue
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1; L = sqrt(dx * dx + dy * dy)
        bx, by = -dy / L, dx / L
        off = rad * L * 0.5 + 0.28
        ax.text(mx + bx * off, my + by * off, f'{_dist(a, b):.2f}', fontsize=label_fs, color=col,
                ha='center', va='center', zorder=5,
                bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none', alpha=0.9))
    _cities(ax, route, scale)
```

</details>

<a id="levels"></a>

## Step-by-step visualization: all subproblems by levels

Each level below is shown completely: all subsets of the required size and **all possible final cities**, in the same order as the textual trace of `held_karp_traced` above.

Each panel is the optimal path that **starts at A**, visits **exactly this subset** of cities, and **ends in the specified city**. The route color corresponds to the final city: B — amber, C — blue, D — green, E — red. Pale circles represent cities that are not included in the current subset.

## How to understand which path is chosen

The grid for level 3 can be confusing. Its 12 panels are **6 different subsets × 2 endings = 12 separate subproblems**, not four groups of competing options. If we group by the final city, we indeed get three panels for each final city. For example, for final city **B**:

- `{A, B, C}` → B
- `{A, B, D}` → B
- `{A, B, E}` → B

But these three panels visit different city sets. They are different subproblems, not alternative solutions to the same one. The algorithm stores all of them because each may be reused as a ready block on level 4.

**Where does the real choice happen?** It happens inside a single subproblem, when the final city can be reached from several different previous cities.

- **Levels 2 and 3 have no real choice.** For three cities, A + one intermediate city + final city, the previous city is unique. For example, `{A, B, C}` ending in B can only come from C: `A → C → B`.
- **Level 4 has 2 possible previous cities**, and level 5 has **3**. This is where the algorithm actually chooses the variant where **ready path to the previous city + final edge** is minimal:

$$ dp[S][j] = \min_{k}\big( dp[S \setminus \{j\}][k] + dist(k, j) \big) $$

## Levels 2–5 and closing as colored tables — where the blocks come from

The colored tables show the main idea of dynamic programming: **compute once, reuse many times**. Each subset receives its own color, and each cell has a coordinate. To avoid mixing levels, the coordinates are different: **level 2 — `1T…4T`**, **level 3 — `1X…4Z`**, **level 4 — `5P…8R`**, **level 5 — `9M…10N`**. Candidate rows refer to those coordinates.

- **Level 2, base.** Four cells: direct edge `A → X` for each city. No choice yet. It is the starting layer. Cell color is the final city.
- **Level 3.** Twelve cells: six subsets × two endings. Cell color is the subset; both endings of one subset have the same color.
- **Level 4.** Cell color is the source subset `S \ {end}` whose ready blocks are inserted here. The same color as in level 3 shows where the ready path came from. Below the title, each candidate is shown as a separate row. The green row with ✓ is selected; red rows are rejected.
- **Level 5.** Four cells: endings B, C, D, E. Color is the source subset with four cities. There are three candidate rows because the previous city can be one of three cities.
- **Closing.** Four cells, one for each final city. Take a ready level-5 path and add the edge `j → A` to close the route. The ✓ marks the endings that produce the minimal tour, 16.75.

Example: the cell `{A, B, C, D} → B` uses the ready block `{A, C, D}` from level 3 and compares two options: through C, `5.66 + 3.16 = 8.82`, and through D, `4.24 + 2.83 = 7.07`. The minimum is through D.

<details>
<summary>Subproblem-table engine</summary>

```python
# ============================================================================
# LEVEL-BY-LEVEL VISUALIZATION ENGINE
# Build the FULL subproblem table and draw every level exhaustively —
# in the same order as held_karp_traced prints above.
#   best[(frozenset of names, end_city)] = (cost, path as a list of names)
# Requires: cities, _dist, draw_route, CITY_FILL (from the cells above)
#           and combinations (imported in the setup cell).
# ============================================================================
names = list(cities)
START = names[0]                                   # 'A'
rest = [c for c in names if c != START]

# BASE — subsets of 2 cities {A, X}, end X
best = {(frozenset([START, j]), j): (_dist(START, j), [START, j]) for j in rest}

# Grow subsets by size (3, 4, 5 cities)
for size in range(3, len(names) + 1):
    for sub in combinations(rest, size - 1):
        S = frozenset((START,) + sub)
        for end in sub:
            prev = S - {end}
            best[(S, end)] = min(
                ((best[(prev, k)][0] + _dist(k, end), best[(prev, k)][1] + [end])
                 for k in prev if k != START),
                key=lambda t: t[0])

def _pairs(r):
    """All (subset, end) pairs of size r — in the same order as the textual trace."""
    out = []
    for sub in combinations(rest, r - 1):          # subsets without A; A is always added
        S = frozenset((START,) + sub)
        for end in sorted(sub):                    # endings in alphabetical order
            out.append((S, end))
    return out
```

</details>

### Level 2 in the code — the **`--- BASE ---`** block

This is the fragment of `held_karp` that creates what the table below shows (direct edges `A → X`):

```python
# --- BASE ---
dp = {(frozenset([0, i]), i): (distance_matrix[0][i], [0, i]) for i in range(1, n)}
dp[(frozenset([0]), 0)] = (0, [0])
```

Each entry `dp[(frozenset([0, i]), i)]` is one cell of this table: subset `{0, i}` (start + city `i`), ending `i`, cost = `distance_matrix[0][i]`, path = `[0, i]`. There is no choice here yet — these are the starting values.

<details>
<summary>Colored-table config + draw(2)</summary>

```python
# ============================================================================
# COLORED LEVEL TABLES — shared settings + per-level config in one dictionary.
# Cell color = source subset; matching colors across levels show
# which ready blocks are plugged in further on.
# ============================================================================
# 6 level-3 subsets (2 endings each) — each gets its own color:
_SUB3 = [frozenset({'A', a, b}) for a, b in [('B','C'),('B','D'),('B','E'),('C','D'),('C','E'),('D','E')]]
SUB_BG = dict(zip(_SUB3, ['#B9D4F2', '#B7E3AC', '#F1E994', '#F8C089', '#F4B6C9', '#D2BCEE']))  # cell background
SUB_FG = dict(zip(_SUB3, ['#245CA6', '#2C8638', '#8A7212', '#C0651A', '#B83258', '#6A40A0']))  # dark accent
# 4 subsets of 4 cities — muted colors (for level 5):
_SUB4 = [frozenset({'A', *t}) for t in [('B','C','D'), ('B','C','E'), ('B','D','E'), ('C','D','E')]]
SUB4_BG = dict(zip(_SUB4, ['#A9D6CE', '#E2CFA6', '#BAC6D4', '#D9BAC8']))
SUB4_FG = dict(zip(_SUB4, ['#1F8377', '#8A6A2E', '#455C70', '#8A4A68']))
CITY_BG = {'B': '#EADCC5', 'C': '#C8D9F0', 'D': '#D2E5C2', 'E': '#F2CECE'}   # light — level-2 background

# cell coordinates (different letters/digits per level):
_ROWS, _ROWS4 = ['X', 'Y', 'Z'], ['P', 'Q', 'R']
L2COORD = {p: f'{i + 1}T' for i, p in enumerate(_pairs(2))}                        # 1T…4T
L3COORD = {p: f'{i % 4 + 1}{_ROWS[i // 4]}' for i, p in enumerate(_pairs(3))}      # 1X…4Z
L4COORD = {p: f'{i % 4 + 5}{_ROWS4[i // 4]}' for i, p in enumerate(_pairs(4))}     # 5P…8R
L5COORD = {p: f'{9 + i % 2}{["M", "N"][i // 2]}' for i, p in enumerate(_pairs(5))} # 9M…10N

def _setname(S): return "{" + ", ".join(sorted(S)) + "}"

def _badge(ax, txt, color):                                # corner badge with the cell coordinate
    ax.text(0.035, 0.965, txt, transform=ax.transAxes, ha='left', va='top', fontsize=10, fontweight='bold',
            color='white', bbox=dict(boxstyle='round,pad=0.25', fc=color, ec='none'), zorder=10)

def _table(pairs, cell, *, nrows, ncols, figsize, suptitle, sfs=13, sy=None, tight_rect=None, **adjust):
    """Shared skeleton of all tables: grid → cell(ax, S, end) per cell → title + layout."""
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize); axes = axes.flatten()
    for ax, (S, end) in zip(axes, pairs):
        cell(ax, S, end)
    fig.suptitle(suptitle, fontsize=sfs, **({'y': sy} if sy is not None else {}))
    if tight_rect is not None:
        plt.tight_layout(rect=tight_rect)
    plt.subplots_adjust(**adjust); plt.show()

def draw_plain_table(pairs, *, bg, badge, coord, lw, label_fs, grid, figsize, suptitle, tight_rect, **adjust):
    """Levels 2–3: simple 2-line header + straight route. bg/badge are functions (S, end) → color."""
    def cell(ax, S, e):
        cost, route = best[(S, e)]
        ax.set_facecolor(bg(S, e))
        draw_route(ax, route, CITY_FILL[e], '', labels=True, lw=lw, scale=0.58, label_fs=label_fs)
        ax.set_title(f'{_setname(S)} → {e}\n{" → ".join(route)} = {cost:.2f}', fontsize=10, linespacing=1.6)
        _badge(ax, coord[(S, e)], badge(S, e))
    _table(pairs, cell, nrows=grid[0], ncols=grid[1], figsize=figsize, suptitle=suptitle, tight_rect=tight_rect, **adjust)

# ---- the whole per-level config in one record (data for the draw dispatcher below) ----
# whe = (column_width, row_height, extra_height) → figsize=(w*cols, h*rows+extra)
# 2–3: bg/badge are lambdas (S, e) (the key differs); 4–5: bg/badge are maps (renderer uses [sub]).
TABLES = {
    2: dict(kind='plain', pairs=2, grid=(1, 4), whe=(3.5, 3.5, 1.4),
            bg=lambda S, e: CITY_BG[e], badge=lambda S, e: CITY_FILL[e], coord=L2COORD,
            lw=2.4, label_fs=7.5, suptitle='Level 2 (base) as a table — direct edges A→X; color = ending city',
            tight_rect=[0, 0, 1, 0.9], adjust=dict(top=0.8, wspace=0.18)),
    3: dict(kind='plain', pairs=3, grid=(3, 4), whe=(3.5, 3.5, 1.6),
            bg=lambda S, e: SUB_BG[S], badge=lambda S, e: SUB_FG[S], coord=L3COORD,
            lw=2, label_fs=7, suptitle='Level 3 as a table — color = subset (its blocks feed level 4)',
            tight_rect=[0, 0, 1, 0.965], adjust=dict(hspace=0.42)),
    4: dict(kind='rich', pairs=4, grid=(3, 4), whe=(4.85, 3.3, 5.8),
            bg=SUB_BG, badge=SUB_FG, head_fg=SUB_FG, pill_coord=L3COORD,
            pill_fg=lambda sub, k: SUB_FG[sub], badge_coord=L4COORD, scale=0.58, label_fs=7, sy=0.992,
            suptitle='Level 4 as a table — color = source subset; green = chosen, red = rejected',
            adjust=dict(left=0.03, right=0.99, top=0.885, bottom=0.03, hspace=0.74, wspace=0.13)),
    5: dict(kind='rich', pairs=5, grid=(2, 2), whe=(5.8, 3.5, 5.0),
            bg=SUB4_BG, badge=SUB4_FG, head_fg=SUB4_FG, pill_coord=L4COORD,
            pill_fg=lambda sub, k: SUB_FG[sub - {k}], badge_coord=L5COORD, scale=0.6, label_fs=8, sy=0.99,
            suptitle='Level 5 as a table — color = 4-city source subset; badges = level-4 cells (5P…8R)',
            adjust=dict(left=0.04, right=0.99, top=0.86, bottom=0.04, hspace=0.62, wspace=0.1)),
}

def draw(level):
    """Draws a level from its TABLES config (plain → draw_plain_table, rich → draw_rich_table)."""
    cfg = dict(TABLES[level])
    kind = cfg.pop('kind')
    pairs = _pairs(cfg.pop('pairs'))
    w, h, extra = cfg.pop('whe'); rows, cols = cfg['grid']
    cfg['figsize'] = (w * cols, h * rows + extra)
    adjust = cfg.pop('adjust')
    (draw_plain_table if kind == 'plain' else draw_rich_table)(pairs, **cfg, **adjust)

draw(2)
```

</details>

![Level 2, base — direct edges A→X for each city.](images/en/03_level2_base.png)

*Level 2, base — direct edges A→X for each city.*

### Level 3 in the code — the first growth pass, `r = 2`

```python
for r in range(2, n + 1):                 # r = 2 -> subsets of 3 cities
    for subset in combinations(range(1, n), r):
        subset = frozenset(subset) | frozenset([0])
        for next_city in subset:
            if next_city == 0:
                continue
            prev_subset = subset - frozenset([next_city])
            dp[(subset, next_city)] = min(
                (
                    dp[(prev_subset, last_city)][0] + distance_matrix[last_city][next_city],
                    dp[(prev_subset, last_city)][1] + [next_city],
                )
                for last_city in prev_subset
                if last_city != 0
            )
```

When `r = 2`, the loop takes subsets with **3 cities**. In each cell, `min(...)` tries all possible previous cities, takes the ready block from level 2, and adds the final edge. Because `prev_subset` contains only two cities, the candidate is unique.

![Level 3 — 12 subproblems: 6 subsets × 2 endings.](images/en/04_level3.png)

*Level 3 — 12 subproblems: 6 subsets × 2 endings.*

### Level 4 in the code — the same loop, next pass `r = 3`

This is the same line `dp[(subset, next_city)] = min(...)`, just with the next value of `r`:

```python
for r in range(2, n + 1):                 # r = 3 -> subsets of 4 cities
    ...
    prev_subset = subset - frozenset([next_city])
    dp[(subset, next_city)] = min(
        (
            dp[(prev_subset, last_city)][0] + distance_matrix[last_city][next_city],
            dp[(prev_subset, last_city)][1] + [next_city],
        )
        for last_city in prev_subset
        if last_city != 0
    )
```

When `r = 3`, subsets contain **4 cities**, and `prev_subset` points to ready level-3 blocks that are already stored in `dp`. Now `min(...)` chooses among several `last_city` values. This is where green selected rows and red rejected rows appear in the visualization.

<details>
<summary>Multicolor titles + draw(4)</summary>

```python
# ============================================================================
# Multicolor title for levels 4–5 and the closing (a regular title cannot do this).
# rich_title is ONE function; draw_rich_table is the shared skeleton of levels 4 and 5.
# ============================================================================
from matplotlib.offsetbox import TextArea, HPacker, VPacker, AnnotationBbox

WIN_G, LOSE_R, BASE = '#1C7A30', '#B3261E', '#2E2E2B'      # green (chosen), red (rejected), dark
def _txt(s, color=BASE, weight='normal', fs=11):
    return TextArea(s, textprops=dict(color=color, fontsize=fs, fontweight=weight))
def _pill(s, fc, fs=9.5):                                  # coordinate badge
    return TextArea(s, textprops=dict(color='white', fontsize=fs, fontweight='bold',
                                      bbox=dict(boxstyle='round,pad=0.2', fc=fc, ec='none')))
def _row(segs): return HPacker(children=segs, align='center', pad=0, sep=0)
def _place_title(ax, rows, gap=16):                        # multi-line title above the plot
    ax.add_artist(AnnotationBbox(VPacker(children=rows, align='center', pad=0, sep=6), (0.5, 1.0),
                  xycoords='axes fraction', xybox=(0, gap), boxcoords='offset points',
                  box_alignment=(0.5, 0.0), frameon=False, pad=0, annotation_clip=False))

def rich_title(ax, S, end, head_fg, pill_coord, pill_fg, fs=11, gap=16):
    """Header {A, B, C} → end (source letters colored) + candidates: green chosen / red rejected."""
    sub = S - {end}
    hdr = [_txt('{ ', fs=fs)]
    for i, v in enumerate(sorted(S)):
        hdr.append(_txt(v, color=(BASE if v == end else head_fg[sub]), weight='bold', fs=fs))   # the end — bold
        if i < len(S) - 1: hdr.append(_txt(', ', fs=fs))
    hdr += [_txt(' } → ', fs=fs), _txt(end, color=BASE, weight='bold', fs=fs), _txt(f' = {best[(S, end)][0]:.2f}', fs=fs)]
    rows = [_row(hdr)]
    preds = sorted(k for k in sub if k != START)
    kb = min(preds, key=lambda k: best[(sub, k)][0] + _dist(k, end))      # the chosen predecessor
    for k in preds:                                        # row = path + source badge + breakdown
        sc, sp = best[(sub, k)]
        es = "+".join(f'{_dist(a, b):.2f}' for a, b in zip(sp, sp[1:])); ed = _dist(k, end)
        clr = WIN_G if k == kb else LOSE_R
        rows.append(_row([_txt(f'({"→".join(sp)}) ', color=clr, fs=fs),
                          _pill(pill_coord[(sub, k)], pill_fg(sub, k), fs=fs - 1.5),
                          _txt(f' = {sc:.2f}({es}) + {ed:.2f} = {sc + ed:.2f}' + ('  ✓' if k == kb else ''), color=clr, fs=fs)]))
    _place_title(ax, rows, gap)

def draw_rich_table(pairs, *, bg, badge, head_fg, pill_coord, pill_fg, badge_coord, scale, label_fs,
                    grid, figsize, suptitle, sy, sfs=14, **adjust):
    """Levels 4–5: multicolor header + candidates. bg/badge are MAPS source subset → color."""
    def cell(ax, S, e):
        sub = S - {e}
        ax.set_facecolor(bg[sub])
        draw_block_route(ax, best[(S, e)][1], label_final=True, scale=scale, label_fs=label_fs)
        rich_title(ax, S, e, head_fg, pill_coord, pill_fg)
        _badge(ax, badge_coord[(S, e)], badge[sub])
    _table(pairs, cell, nrows=grid[0], ncols=grid[1], figsize=figsize, suptitle=suptitle, sfs=sfs, sy=sy, **adjust)

draw(4)
```

</details>

![Level 4 — choosing between candidates built from level-3 blocks.](images/en/05_level4.png)

*Level 4 — choosing between candidates built from level-3 blocks.*

## Level 4. Explanation of the first cell, orange 5P

## Why `min(8.82, 7.07) = 7.07` and route A → C → D → B

Consider the cell **`{A, B, C, D} → B`**. It asks:

> What is the shortest path that starts at A, visits exactly A, B, C, D, and ends in B?

Since the path must end in B, the previous city can be either C or D. Therefore, there are two candidates:

### Candidate 1 — arrive in B from C

- Ready block: shortest path through `{A, C, D}` ending in C.
- From the previous level, this is `A → D → C` with cost `5.66`.
- Add the new edge C→B with cost `3.16`.
- Total: `5.66 + 3.16 = 8.82`.

### Candidate 2 — arrive in B from D

- Ready block: shortest path through `{A, C, D}` ending in D.
- From the previous level, this is `A → C → D` with cost `4.24`.
- Add the new edge D→B with cost `2.83`.
- Total: `4.24 + 2.83 = 7.07`.

Because `7.07 < 8.82`, the second candidate wins:

```text
A → C → D → B
```

### Where did C before D come from?

It came from the already-computed level-3 block `{A, C, D} → D`. That block was optimal by itself: to reach D while visiting A, C, and D, the best path is `A → C → D`. Level 4 does not rebuild it from scratch. It reuses it and adds one new edge, D→B.

### Level 5 in the code — the same loop, final pass `r = 4`

```python
for r in range(2, n + 1):                 # r = 4 -> the subset of all 5 cities
    ...
    dp[(subset, next_city)] = min(
        (
            dp[(prev_subset, last_city)][0] + distance_matrix[last_city][next_city],
            dp[(prev_subset, last_city)][1] + [next_city],
        )
        for last_city in prev_subset
        if last_city != 0
    )
```

For `r = 4`, each subset contains all five cities. For each final city, the previous city can be one of three alternatives. The algorithm again uses the same recurrence and chooses the cheapest candidate.

![Level 5 — full paths through all cities, before returning to A.](images/en/06_level5.png)

*Level 5 — full paths through all cities, before returning to A.*

### Closing in the code — the final route-closing block

```python
# --- CLOSE THE ROUTE ---
all_cities = frozenset(range(n))
result = min(
    (
        dp[(all_cities, last_city)][0] + distance_matrix[last_city][0],
        dp[(all_cities, last_city)][1] + [0],
    )
    for last_city in range(1, n)
)
```

Here the algorithm takes the ready paths through all cities, adds the return edge to the start, and chooses the minimum.

<details>
<summary>Closing-table code</summary>

```python
def draw_closing_table(pw=5.6, ph=3.5):
    S5 = frozenset(cities)
    tours = {e: best[(S5, e)][0] + _dist(e, START) for e in rest}
    mn = min(tours.values())                               # the optimal tour
    def cell(ax, S, j):
        sub = S - {j}; l5cost, l5path = best[(S, j)]; closed = l5path + [START]
        win = abs(tours[j] - mn) < 1e-9; clr = WIN_G if win else LOSE_R
        ax.set_facecolor(SUB4_BG[sub])
        draw_block_route(ax, closed, label_final=True, scale=0.6, label_fs=8)   # level-5 path + coral edge j→A
        hdr = [_txt('full tour via ', fs=11), _txt(j, color=SUB4_FG[sub], weight='bold', fs=11),
               _txt(f' = {tours[j]:.2f}', weight='bold', fs=11), _txt('  ✓' if win else '', color=WIN_G, weight='bold', fs=11)]
        line = [_txt(f'({"→".join(l5path)}) ', color=clr, fs=11), _pill(L5COORD[(S, j)], SUB4_FG[sub], fs=9.5),
                _txt(f' + {j}→A = {l5cost:.2f} + {_dist(j, START):.2f} = {tours[j]:.2f}', color=clr, fs=11)]
        _place_title(ax, [_row(hdr), _row(line)])
    _table(_pairs(5), cell, nrows=2, ncols=2, figsize=(pw * 2, ph * 2 + 3.4),
           suptitle=f'Closing as a table — level-5 path (badge) + edge back to A; ✓ = optimal tour (minimum = {mn:.2f})',
           sy=0.99, left=0.04, right=0.99, top=0.88, bottom=0.04, hspace=0.42, wspace=0.1)

draw_closing_table()
```

</details>

![Closing the route — adding the final edge back to A.](images/en/07_closing.png)

*Closing the route — adding the final edge back to A.*

## Running the final algorithm

```python
# Run the algorithm
min_distance, optimal_path = held_karp(distance_matrix)

print("Minimum route distance:", min_distance)
print("Optimal route by city indices:", optimal_path)

# Convert indices to city names for readability
city_names = list(cities.keys())
optimal_route_names = [city_names[i] for i in optimal_path]
print("Optimal route:", " -> ".join(optimal_route_names))
```

```text
Minimum route distance: 16.746578547999732
Optimal route by city indices: [0, 2, 1, 3, 4, 0]
Optimal route: A -> C -> B -> D -> E -> A
```

<a id="why-faster"></a>

## Why it is faster than brute force: compute once, reuse many times

Brute force treats routes as independent. Even if two routes share the same beginning or the same internal segment, brute force recalculates that segment again.

Held–Karp stores each meaningful subproblem once. A value such as `dp[{A, C, D}][D]` can be reused many times when building larger subsets. This is the central advantage of dynamic programming.

In visual terms:

- Brute force is like a tree: many branches contain repeated parts.
- Dynamic programming is like a directed acyclic graph: repeated parts are merged into one stored block.

<details>
<summary>Code of the “brute force vs DP” diagram</summary>

```python
# Diagram: brute force (tree, shared parts recomputed) vs DP (graph, computed once)
fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 5.2))
for ax in (axL, axR):
    ax.axis('off'); ax.set_xlim(0, 1); ax.set_ylim(0, 1)

# LEFT — brute force
axL.set_title('Brute force: the shared prefix is computed AGAIN', fontsize=12.5, fontweight='bold', color='#B3261E')
for rt, y in [('A → C → B → D → E → A', 0.80), ('A → C → E → D → B → A', 0.63), ('A → C → D → B → E → A', 0.46)]:
    axL.text(0.05, y, 'A → C', fontsize=14, fontweight='bold', color='white', va='center',
             bbox=dict(boxstyle='round,pad=0.25', fc='#B3261E', ec='none'))
    axL.text(0.27, y, rt[len('A → C'):], fontsize=14, color='#2E2E2B', va='center')
axL.text(0.5, 0.16, 'Segment A→C (and longer shared prefixes) is re-summed\nin each of the 24 routes — wasted work.',
         fontsize=11, ha='center', va='center', color='#555', style='italic')

# RIGHT — DP
axR.set_title('DP: a block is computed ONCE → reused many times', fontsize=12.5, fontweight='bold', color='#1C7A30')
axR.text(0.17, 0.5, '{A, C} → C\n= 2.83', fontsize=12, fontweight='bold', ha='center', va='center',
         bbox=dict(boxstyle='round,pad=0.4', fc='#C8D9F0', ec='#245CA6', lw=2))
for txt, yy in [('{A, B, C} → B', 0.84), ('{A, C, D} → D', 0.5), ('{A, C, E} → E', 0.16)]:
    axR.annotate('', xy=(0.63, yy), xytext=(0.30, 0.5),
                 arrowprops=dict(arrowstyle='-|>', color='#245CA6', lw=2))
    axR.text(0.80, yy, txt, fontsize=11, ha='center', va='center',
             bbox=dict(boxstyle='round,pad=0.3', fc='#EAF1FB', ec='#9DBCE3'))
axR.text(0.5, 0.03, 'computed once  →  plugged into 3 cells of level 3',
         fontsize=11, ha='center', color='#1C7A30', fontweight='bold')
plt.tight_layout(); plt.show()
```

</details>

![Brute force re-sums the shared prefix; DP computes it once and reuses it.](images/en/08_brute_vs_dp.png)

*Brute force re-sums the shared prefix; DP computes it once and reuses it.*

### Counter: how many times each block is reused

The dynamic-programming table is valuable because one computed block can be used by several later states. For example, a shortest path for a subset of three cities may be reused in several different level-4 candidates.

<details>
<summary>Reuse-counter code</summary>

```python
# How many times each ready block is used later (the essence of DP)
from collections import Counter
from math import factorial

uses = Counter(); n = len(cities)
for r in range(3, n + 1):                       # levels 3..5 read smaller blocks
    for S, end in _pairs(r):
        prev = S - {end}
        for k in prev:
            if k != START:
                uses[(prev, k)] += 1
full = frozenset(cities)
for end in sorted(c for c in cities if c != START):   # the closing reads level-5 blocks
    uses[(full, end)] += 1

print("How many times EACH ready block is used later:\n")
for r in range(2, n + 1):
    blocks = [(S, e) for (S, e) in best if len(S) == r]
    if not blocks:
        continue
    per = min(uses[(S, e)] for (S, e) in blocks)
    dest = "the closing" if r == n else f"level {r + 1}"
    print(f"  Level {r}: {len(blocks):2} blocks — each computed once, used {per} time(s) in {dest}")

who = [f"{{{', '.join(sorted(S))}}} → {e}" for (S, e) in _pairs(3) if (S - {e}) == frozenset({'A', 'C'})]
print(f"\nFor example, the block {{A, C}} → C (= {best[(frozenset({'A', 'C'}), 'C')][0]:.2f}) is computed ONCE "
      f"and then plugged into {len(who)} cells of level 3:")
for w in who:
    print("   • " + w)

computed = sum(1 for (S, e) in best if len(S) >= 2); reads = sum(uses.values())
print(f"\nSummary (n = {n}):")
print(f"  Held–Karp: {computed} subproblems, each computed once; {reads} reads of ready blocks in total.")
print(f"  Brute force: {factorial(n - 1)} full routes, each summing {n} edges — shared prefixes recomputed every time.")

# visually: how many times each block is used, by level
levels, per_use = [], []
for r in range(2, n + 1):
    blocks = [(S, e) for (S, e) in best if len(S) == r]
    if blocks:
        levels.append(f"level {r}"); per_use.append(min(uses[(S, e)] for (S, e) in blocks))
fig, ax = plt.subplots(figsize=(6.6, 3.6))
bars = ax.bar(levels, per_use, color=['#245CA6', '#2C8638', '#C0651A', '#8A4A68'])
ax.bar_label(bars, fmt='%d×', fontsize=13, fontweight='bold')
ax.set_ylabel('uses of each block')
ax.set_title('Each block is computed once and then reused this many times')
ax.set_ylim(0, max(per_use) + 0.8); ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout(); plt.show()
```

</details>

```text
How many times EACH ready block is used later:

  Level 2:  4 blocks — each computed once, used 3 time(s) in level 3
  Level 3: 12 blocks — each computed once, used 2 time(s) in level 4
  Level 4: 12 blocks — each computed once, used 1 time(s) in level 5
  Level 5:  4 blocks — each computed once, used 1 time(s) in the closing

For example, the block {A, C} → C (= 2.83) is computed ONCE and then plugged into 3 cells of level 3:
   • {A, B, C} → B
   • {A, C, D} → D
   • {A, C, E} → E

Summary (n = 5):
  Held–Karp: 32 subproblems, each computed once; 52 reads of ready blocks in total.
  Brute force: 24 full routes, each summing 5 edges — shared prefixes recomputed every time.
<Figure size 660x360 with 1 Axes>
```

![How many times each block is reused, by level.](images/en/09_block_reuse.png)

*How many times each block is reused, by level.*

<a id="complexity"></a>

## Complexity

### Brute force

Brute force checks every permutation of the cities. If the starting city is fixed, it checks $(n - 1)!$ routes. If the start is not fixed, it checks $n!$ permutations. For each route, the algorithm sums about $n$ edges.

- Number of routes: factorial growth.
- Time complexity: usually described as $O(n!)$.
- Memory usage: small if routes are generated lazily.

### Held–Karp

Held–Karp stores states of the form:

```text
(subset of cities, final city)
```

There are approximately $n \cdot 2^n$ such states, and for each state the algorithm may try up to $n$ previous cities. Therefore:

$$ O(n^2 \cdot 2^n) $$

The memory complexity is:

$$ O(n \cdot 2^n) $$

This is still exponential, but it is much better than factorial growth. For example, for $n = 20$: brute force gives $20! \approx 2.4 \times 10^{18}$ candidate routes, while Held–Karp needs only about $20^2 \cdot 2^{20} \approx 4 \times 10^8$ operations — billions of times less.

## Visual result

<details>
<summary>Optimal-route figure code</summary>

```python
route = optimal_route_names  # ['A', 'C', 'B', 'D', 'E', 'A']

fig, ax = plt.subplots(figsize=(7, 6))

# Route arrows
for i in range(len(route) - 1):
    x1, y1 = cities[route[i]]
    x2, y2 = cities[route[i + 1]]
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='-|>', color='#E07A5F', lw=2.2,
                                shrinkA=20, shrinkB=20), zorder=2)

# City points
for name, (x, y) in cities.items():
    ax.scatter(x, y, s=600, color='#4F86C6', zorder=3,
               edgecolors='white', linewidths=2)
    ax.text(x, y, name, color='white', ha='center', va='center',
            fontsize=15, fontweight='bold', zorder=4)

ax.set_title(f'Optimal route: {" → ".join(route)}\nLength ≈ {min_distance:.2f}')
ax.set_xlabel('X'); ax.set_ylabel('Y')
ax.grid(True, alpha=0.3); ax.set_aspect('equal')
plt.tight_layout()
plt.show()
```

</details>

![Optimal route A → C → B → D → E → A.](images/en/10_optimal_route.png)

*Optimal route A → C → B → D → E → A.*

<details>
<summary>Complexity-plot code</summary>

```python
from math import factorial

ns = list(range(2, 16))
brute = [factorial(n) for n in ns]              # O(n!)
hk = [n ** 2 * 2 ** n for n in ns]              # O(n² · 2ⁿ)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(ns, brute, 'o-', label='Brute force  O(n!)', color='#E07A5F')
ax.plot(ns, hk, 's-', label='Held–Karp  O(n²·2ⁿ)', color='#4F86C6')
ax.set_yscale('log')  # log scale, because the numbers are huge
ax.set_xlabel('Number of cities n')
ax.set_ylabel('Number of operations (log scale)')
ax.set_title('Growth of computational work')
ax.legend(); ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

</details>

![Growth of computational work: O(n!) vs O(n²·2ⁿ).](images/en/11_complexity_growth.png)

*Growth of computational work: O(n!) vs O(n²·2ⁿ).*

## Meaning

The Held–Karp algorithm (1962) was the **first exact TSP algorithm substantially faster than naive enumeration**, and it is still the asymptotically fastest known exact method for the general case. Its value:

- it clearly demonstrates the power of dynamic programming — memoization and optimal substructure;
- it returns a **guaranteed optimal** route, unlike heuristics;
- it is practical for small and medium instances — roughly up to 15–20 cities.

This project demonstrates an important algorithmic idea:

> Better algorithms are not always about giving up exactness. Sometimes they are about avoiding repeated work.

Both brute force and Held–Karp find the exact optimal route. The difference is that brute force forgets everything between routes, while Held–Karp remembers subproblem answers and builds larger answers from them.

## Conclusions

- The brute-force method is easy to understand and guarantees the optimal route, but its factorial complexity makes it practical only for very small inputs.
- Held–Karp also gives the exact optimal route, but uses dynamic programming to avoid repeated work.
- Its complexity, $O(n^2 \cdot 2^n)$, is still exponential, but significantly better than $O(n!)$.
- The distance matrix makes repeated distance lookups fast and keeps the algorithm clean.
- `frozenset` is a convenient way to represent subsets as dictionary keys because it is immutable, hashable, and order-independent.
- The example with five cities clearly shows that both methods return the same route: **A → C → B → D → E → A**, length ≈ **16.75**.


# Original vs optimized

Settings: size 950, 1,000,000 points, seed 0.
Both versions use the same random numbers, so the pictures should match pixel for pixel.

- Identical pictures: 50 of 50
- Total time: original 65.0s, optimized 1.02s (64x faster)
- Not counted: the first time the optimized version runs, numba spends a few seconds compiling it, then caches the result in __pycache__.

| # | fractal | original | optimized | faster | different pixels |
|---|---|---|---|---|---|
| 0 | `nflake(3, 2)` | 1.28s | 0.017s | 77x | 0 |
| 1 | `nflake(3, 2.8)` | 1.58s | 0.017s | 91x | 0 |
| 2 | `nflake(4, 2.25)` | 1.57s | 0.020s | 77x | 0 |
| 3 | `nflake(5, 2)` | 1.42s | 0.017s | 84x | 0 |
| 4 | `nflake(6, 1.8)` | 1.33s | 0.017s | 79x | 0 |
| 5 | `carpet(1.5, 0)` | 1.53s | 0.042s | 36x | 0 |
| 6 | `vicsek(1.5, 0)` | 1.23s | 0.016s | 76x | 0 |
| 7 | `avoiding_center_circle(100, 1.9)` | 1.58s | 0.021s | 74x | 0 |
| 8 | `avoiding_center_circle(100, 2)` | 1.64s | 0.023s | 70x | 0 |
| 9 | `avoiding_center_circle(100, 2.5)` | 1.57s | 0.023s | 68x | 0 |
| 10 | `no_neighbors_n_away_cw(3, 1, 2.667)` | 1.01s | 0.018s | 57x | 0 |
| 11 | `no_neighbors_n_away_cw(4, 2, 2)` | 1.16s | 0.017s | 70x | 0 |
| 12 | `no_neighbors_n_away_cw(5, 1, 2)` | 1.27s | 0.017s | 74x | 0 |
| 13 | `no_neighbors_n_away_cw(5, 2, 2)` | 1.20s | 0.018s | 66x | 0 |
| 14 | `no_repeats_if_last_n_same(4, 2, 2)` | 1.49s | 0.022s | 69x | 0 |
| 15 | `no_repeats_if_last_n_same(5, 1, 1.69)` | 1.15s | 0.014s | 80x | 0 |
| 16 | `no_repeats_if_last_n_same(5, 1, 2.59)` | 1.21s | 0.015s | 81x | 0 |
| 17 | `no_repeats_if_last_n_same(6, 1, 1.7)` | 1.21s | 0.015s | 80x | 0 |
| 18 | `no_repeats_if_last_n_same(6, 4, 2)` | 1.46s | 0.023s | 63x | 0 |
| 19 | `no_neighbors_if_last_n_same(4, 2, 2)` | 1.25s | 0.022s | 58x | 0 |
| 20 | `no_neighbors_if_last_n_same(4, 2, 2.6)` | 1.30s | 0.022s | 59x | 0 |
| 21 | `no_neighbors_if_last_n_same(4, 3, 2.6)` | 1.48s | 0.025s | 60x | 0 |
| 22 | `no_neighbors_if_last_n_same(4, 2, 3.15)` | 1.32s | 0.026s | 52x | 0 |
| 23 | `no_neighbors_if_last_n_same(5, 2, 2)` | 1.31s | 0.021s | 63x | 0 |
| 24 | `no_neighbors_if_last_n_same(5, 2, 2.6)` | 1.31s | 0.020s | 66x | 0 |
| 25 | `no_neighbors_if_last_n_same(6, 1, 2)` | 1.26s | 0.020s | 62x | 0 |
| 26 | `no_neighbors_if_last_n_same(6, 2, 2)` | 1.45s | 0.020s | 74x | 0 |
| 27 | `no_cw_neighbor_if_last_n_same(4, 2, 2)` | 1.49s | 0.022s | 67x | 0 |
| 28 | `no_cw_neighbor_if_last_n_same(5, 10, 2)` | 1.60s | 0.022s | 71x | 0 |
| 29 | `no_cw_neighbor_if_last_n_same(6, 1, 1.5)` | 1.30s | 0.017s | 74x | 0 |
| 30 | `no_cw_neighbor_if_last_n_same(6, 1, 1.8)` | 1.37s | 0.017s | 80x | 0 |
| 31 | `no_cw_neighbor_if_last_n_same(6, 1, 1.9)` | 1.30s | 0.019s | 69x | 0 |
| 32 | `no_cw_neighbor_if_last_n_same(6, 1, 2)` | 1.33s | 0.019s | 71x | 0 |
| 33 | `no_cw_neighbor_if_last_n_same(6, 10, 1.85)` | 1.61s | 0.023s | 69x | 0 |
| 34 | `no_cw_neighbor_if_last_n_same(8, 10, 1.7)` | 1.74s | 0.021s | 82x | 0 |
| 35 | `restricted_fractal_2(3, 2)` | 0.79s | 0.017s | 47x | 0 |
| 36 | `restricted_fractal_2(3, 2.8)` | 0.84s | 0.017s | 48x | 0 |
| 37 | `restricted_fractal_2(4, 2.25)` | 1.01s | 0.021s | 47x | 0 |
| 38 | `restricted_fractal_2(5, 2)` | 1.12s | 0.017s | 64x | 0 |
| 39 | `restricted_fractal_2(6, 1.8)` | 1.19s | 0.017s | 70x | 0 |
| 40 | `no_cw_neighbors_2(4, 2.615)` | 0.94s | 0.019s | 49x | 0 |
| 41 | `no_cw_neighbors_2(4, 3.15)` | 1.09s | 0.020s | 53x | 0 |
| 42 | `no_cw_neighbors_2(5, 1.97)` | 1.10s | 0.019s | 59x | 0 |
| 43 | `no_cw_neighbors_2(5, 2.24)` | 1.06s | 0.019s | 57x | 0 |
| 44 | `no_cw_neighbors_2(5, 2.42)` | 1.08s | 0.019s | 56x | 0 |
| 45 | `no_cw_neighbors_2(6, 1.7)` | 1.07s | 0.019s | 56x | 0 |
| 46 | `no_cw_neighbors_2(6, 2)` | 1.22s | 0.019s | 65x | 0 |
| 47 | `no_cw_neighbors_2(6, 2.2)` | 1.41s | 0.020s | 69x | 0 |
| 48 | `no_cw_neighbors_2(8, 1.8)` | 1.31s | 0.027s | 48x | 0 |
| 49 | `avoiding_center_circle(200, 2.5)` | 1.46s | 0.040s | 37x | 0 |

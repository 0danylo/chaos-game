# Optimized version

Same fractals, same rules and same settings as `../main.py` and `../fractals.py`, but much faster.

What changed:
- The loops are compiled with [numba](https://numba.pydata.org/) instead of running as plain Python.
- Points are drawn into a numpy array instead of calling pygame `get_at`/`set_at` for every point.
- `normalize_brightness` is also compiled, and uses the grayscale scaling the saved images in `../images` were made with.
- No pygame window. Images are saved with Pillow.

With the same seed, both versions give the same pixels. The odd behaviors in the original
(for example `i -= 1` not repeating a step) are kept on purpose so the output matches.

## Run

```bash
pip install -r requirements.txt
```

```bash
python main.py                                   # all 50 fractals at 3950 px, 20M points
python main.py --only 0 36                       # just some of them
python main.py --size 950 --points 1000000       # smaller and quicker
python main.py --seed 0                          # same picture every time
```

Images go to `images/`.

## Compare with the original

```bash
python compare.py
```

This runs both versions with the same seed and settings, saves the pictures to
`comparison/original/` and `comparison/optimized/`, and writes `comparison/results.md`
with times and the number of pixels that differ. `comparison/side_by_side.png` shows
all pairs in one image.

Results already in this folder (950 px, 1M points, the settings of `../images`):
all 50 pictures identical, original 65.0s total, optimized 1.02s (64x faster).

At the full settings in `../main.py` (3950 px, 20M points), checked on fractals 0, 14 and 36:
all identical, original 17-30s each, optimized 0.4-0.6s each (31-73x faster).
Those images are not saved here because each one is several MB.

## Website

`web/index.html` is a page for trying out the rule sets in the browser. Open it directly, no server needed.

- **Rule sets:** Polygon (any vertex), Avoid circle, and Block vertices. Block vertices covers all the
  restricted rules in `../fractals.py`: pick which steps from the last vertex are blocked, how many
  same picks in a row it takes before the rule applies, and whether blocked picks still count as the
  last pick (how `restricted_fractal_2` works).
- **Shared settings:** sides, extra vertices (edge midpoints, center), and jump. Carpet and Vicsek
  are a square with midpoints or a center.
- **Presets:** all 50 fractals from `main.py`.
- **Drawing:** points, resolution, color by vertex, brightness scaling (log, linear, or like `main.py`),
  and random seed.

The drawing runs in a background thread, shows a quick preview first, and then fills in the rest.
In my tests, 2 million points took about 0.12 seconds.

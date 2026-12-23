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
It is live at https://0danylo.github.io/chaos-game/optimized/web/.

- **Rule sets:** Any vertex, Avoid circle, and Block vertices. Block vertices covers all the
  restricted rules in `../fractals.py`: pick which steps from the last vertex are blocked, how many
  same picks in a row it takes before the rule applies, and whether blocked picks still count as the
  last pick (how `restricted_fractal_2` works).
- **Shared settings:** sides, extra vertices (edge midpoints, center), and jump. Carpet and Vicsek
  are a square with midpoints or a center.
- **Examples:** all 50 fractals from `main.py`, as a gallery of thumbnails with plain names.
- **Drawing:** points, color by vertex, screen resolution, brightness scaling (log, linear, or
  clipped like `normalize_brightness` in `main.py`), and random seed.
- **Zoom:** scroll, pinch, drag, double-click, or the keyboard (+, −, arrows, 0). While the view
  moves, the last picture is stretched; when it stops, the fractal is drawn again with only the
  points that land in view.
- **Save:** PNG at 2000, 4000 or 6000 px of whatever is in view, with the points scaled up so it
  is as dense as on screen. It is drawn in a separate thread, with progress and a cancel button.
- **Help on hover:** the longer explanations sit behind small "?" buttons (hover, focus or tap),
  and the less used settings are under "More options", so the panel fits on a laptop screen.

The drawing runs in a background thread, shows a quick preview first, and then fills in the rest.
In my tests, 2 million points took about 0.12 seconds.

Another thread resizes each frame to the screen's own pixels, averaging light rather than pixel
values. Left to the browser, a grainy picture shown at 90% or 110% of its size gets a faint grid
about every 10 pixels (dots on some rows and columns stay sharp, the rest are split over two
pixels and look dimmer), and the whole picture looks darker than it is.

### How zooming stays fast

Zoomed in, almost every point of the plain chaos game lands outside the view: at x1000 on the
Sierpinski triangle, 20 seconds gave fewer than 7,000 points. For Any vertex and Block vertices,
every move is "go 1/jump of the way to vertex j", so the point after the next L moves is
`r^L * q + c_w`, where `q` is the point now, `r = 1 - 1/jump`, and `c_w` depends only on the list
`w` of those L picks. The page keeps the lists whose copy of the whole shape touches the view,
and each step of the chain plots one of them, picked with the probability the rule gives it from
the chain's current state (the last vertex used and how many times in a row). That draws the same
picture as the plain method, and nearly every point lands in view at any depth: 2 million points
at x100,000 took 0.5 to 1.6 seconds in my tests. Shapes whose copies overlap a lot (large jumps,
like example 41) keep too many lists deep in, so the page stops refining them, the copies stay
bigger than the view and fewer points land in it. Timing all 50 examples at x30, x1000 and
x30,000, most views took about a second for 2 million points; examples 16, 22, 24, 40, 41, 44
and 47 took from 4 seconds to several minutes at the deepest of those, and the Avoid circle
examples (7, 8, 9, 49) about 100 seconds already at x30.

Checked against dense plain renders of the same region on 15 examples (correlation 0.99 or more,
against 0.04 to 0.57 for a region shifted by 2%). Avoid circle, and "blocked picks still count"
with more than 1 same pick in a row, do not fit this form and use the plain method. A zoomed
drawing stops after 60 seconds if it has not reached its points by then. At full zoom out the page draws exactly the same pixels as
before zoom was added.

### 3D

`web/3d/index.html` plays the same game with the corners of a solid, live at
https://0danylo.github.io/chaos-game/optimized/web/3d/. It requires WebGL 2.

- **Shapes:** tetrahedron, cube, octahedron, dodecahedron and icosahedron, with edge midpoints,
  face centers or the center added. A cube with edge midpoints at jump 1.5 is the Menger sponge.
- **Rules:** any vertex, no repeats, or no neighbors (never a vertex at the shortest distance from
  the last one).
- **Looks:** Solid keeps the nearest point in each pixel and shades it with eye-dome lighting
  (darker where nearby points are closer to the eye), which brings out holes and edges. Glow adds
  up every point like the 2D page, optionally dimmer toward the back.
- **View:** drag to turn, shift or right drag (or two fingers) to move, scroll or pinch to zoom,
  arrows, +, − and 0 on the keyboard. It spins on its own unless the system asks for less motion.

In the solid look, a fractal that fills more of space puts fewer points on its near surface, so
the dots grow with the fractal's dimension (log of the number of copies over log of 1/scale, with
the rules counted through the growth rate of allowed sequences): 1 pixel for the Sierpinski
tetrahedron (dimension 2), 3 for the Menger sponge (2.73) at 2 million points. 2 million points
take about 0.2 seconds to make.

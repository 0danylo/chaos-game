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
It is live at https://0danylo.github.io/chaos-game/. A workflow (`.github/workflows/pages.yml`)
publishes only that page, plus redirects from its old addresses; nothing else in the repo is served.

- **Rules:** Any vertex, or Block vertices, which covers all the restricted rules in
  `../fractals.py`: pick which steps from the last vertex are blocked, how many same picks in a
  row it takes before the rule applies, and whether blocked picks still count as the last pick
  (how `restricted_fractal_2` works).
- **Center hole:** with either rule, skip any move that would land inside a circle or a regular polygon
  (3, 4, 5, 6 or 8 sides) in the middle, of a chosen size, with polygons turned by a chosen angle. A
  circle with Any vertex is `avoiding_center_circle`.
- **Shared settings:** sides, 1/jump (each move goes 1/jump of the way), and extra points (edge
  midpoints, center). Carpet and Vicsek are a square with midpoints or a center.
- **Examples:** the fractals from `main.py` except its pentagon and hexagon flakes (48), as a
  gallery of thumbnails with plain names.
- **Drawing:** points, color by vertex, resolution, and brightness scaling (linear by default, log,
  or clipped like `normalize_brightness` in `main.py`). The resolution choices are the picture's
  size on the screen when the page opens, in device pixels, and that times 1/2, 3/4, 3/2 and 2
  (200 to 3000 px); the screen size is the default. A typed jump keeps every digit. Its box is
  wider than the others, always shows its arrows, and widens for up to 10 decimals; the arrows
  step by 0.0001.
- **Seed:** the random seed, typed in or replaced with a random one by New seed.
- **Undo:** Ctrl+Z (Cmd+Z on a Mac) undoes the last change of settings or of the view,
  Ctrl+Shift+Z or Ctrl+Y redoes it. A drag, a burst of scrolling, a key press or dragging a
  slider is one change. Picking an example and the reset of the view that comes with it are one.
- **Zoom:** scroll, pinch, drag, double-click, or the keyboard (+, −, arrows, 0), up to
  x1,000,000,000. While the view
  moves, the last picture is stretched; when it stops, the fractal is drawn again with only the
  points that land in view.
- **Save:** PNG at 2000, 4000 or 6000 px of whatever is in view, with the points scaled up so it
  is as dense as on screen. It is drawn in a separate thread, with progress and a cancel button.
- **Help on hover:** explanations of the rules, the jump and brightness sit behind small "?"
  buttons (hover, focus or tap).
- **Links:** the address follows the settings as they change, so it can be shared or bookmarked,
  and settings can be given in it, as the projects page does when you click its chaos game
  picture. Keys: `rule` (polygon, restrict or circle), `sides`, `mid`, `center` (0 or 1),
  `jump`, `radius` (percent of the shape's size), `hole` (-1 for none, 0 for a circle, or 3, 4, 5,
  6, 8 sides; `rule=circle` means Any vertex with a circle unless `hole` says otherwise), `holeangle`
  (degrees clockwise),
  `blocked` (signed steps, like `1,-1`), `nsame`, `raw` (0 or 1), `seed`, the view `x`, `y`, `s`
  (0 to 1 across the picture), `turn` (degrees clockwise; the whole layout turns about the
  middle and shrinks to fit), and for drawing `points`, `res` (200 to 3000), `color` (white or
  vertex), `scale` (linear, log or original), `exposure` (0.25 to 6) and `labels` (0 or 1).
  Anything left out or unreadable keeps its usual value. The address the page writes has the
  shape and the seed, and drawing settings only when changed; it leaves out the view.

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
at x100,000 took 0.5 to 1.6 seconds in my tests. Lists the rule never allows (a move to a
blocked vertex, or a move that surely lands in the hole) are left out as they are found, so the
lists that can happen go deeper. Shapes whose copies still overlap a lot (large jumps, like
example 20, counting from 0) keep too many lists deep in, so the page stops refining them, the
copies stay bigger than the view and fewer points land in it. Timing 2 million points on the 21
examples that were slow somewhere from x100,000 to x1,000,000,000: 11 of them (18, 23, 30, 38,
39, 41, 42, 44, 45, 46 and 47) went from over 10 seconds to 0.4 to 3.8 seconds at every depth
(18 takes 6.6 at the deepest). Examples 20 and 22 still take over 10 seconds from x100,000; 7, 14
and 19 from x10,000,000; 24 from x100,000,000; and 16 takes 9 seconds at x1,000,000,000.
Leaving those lists out does not change the picture: on 10 views, per-block differences between
drawings with and without it matched sampling noise (chi-square per block 0.91 to 1.03, against
0.97 to 1.16 between two drawings without it).

Checked against dense plain renders of the same region on 15 examples (correlation 0.99 or more,
against 0.04 to 0.57 for a region shifted by 2%). "Blocked picks still count" with more than 1
same pick in a row, or together with a hole, does not fit this form and uses the plain method.

With a hole, a pick whose move would land in it is skipped and picked again, so the chance of
each move depends on where the point is: from a point x it goes to each of the n(x) vertices it
can reach with chance 1/n(x). The tables are then keyed by the chain's last 3 moves (2 with more
than 16 vertices), which put the point in a small copy of the shape. For each list, the point
before each of its later moves lies in a known circle, so most moves can be judged from the list
alone: each vertex's move lands surely outside the hole, surely inside, or maybe either. Sure
moves give their exact chance in the list's weight. For moves with a "maybe", the weight uses a
lower bound for n, and each time the list is picked, the page follows those moves from the
actual point, drops it if one lands in the hole, and keeps it with chance (bounds) / (actual
n's). Kept points come with exactly the plain game's chances: on 6 views of 4 hole setups at x8,
per-block differences from plain renders matched sampling noise (chi-square per block 0.94 to
1.21), while leaving out the check gave 177 to 1758. At x100,000, 2 million points took 1 to 5
seconds (0.2 to 0.9 without the hole); before, the plain method got almost no points there.
At x1,000,000,000 the pictures are as detailed as at x1,000,000 and take about as long: 0.2 to
1.4 seconds without a hole, 1.3 to 1.9 with example 6's circle, 4 to 15 with a hexagon hole and
Block vertices (from spot to spot more than from depth to depth). A zoomed
drawing stops after 60 seconds if it has not reached its points by then. At full zoom out the page draws exactly the same pixels as
before zoom was added.

### 3D

The 3D version moved to its own repo, https://github.com/0danylo/chaos-game-3d, live at
https://0danylo.github.io/chaos-game-3d/.

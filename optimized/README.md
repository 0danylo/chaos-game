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
- **Rotation:** a slider, typed degrees (clockwise), or twisting two fingers, which starts after
  15 degrees so that a plain pinch does not turn the picture. It turns about the middle of the
  view and keeps the zoom. At full view a turned triangle or square is drawn smaller, so it still
  fits. It is part of the view: Reset view and undo cover it. Turning does not change the
  brightness: the drawing takes over the brightness level of the one before it.
- **Save:** PNG at 2000, 4000 or 6000 px of whatever is in view, with the points scaled up so it
  is as dense as on screen. It is drawn in a separate thread, with progress and a cancel button.
- **Typing a number:** the picture follows each digit. An unfinished number or one out of range
  waits until Enter is pressed or the box is left. However long it takes, it is one undo step.
- **Typing on a phone:** the picture is held at the top of the page. While a number is typed it is
  small, so the box fits between it and the keyboard; on a phone held sideways only the box does.
  Return or touching a slider closes the keyboard.
- **Help on hover:** explanations of the rules, the jump and brightness sit behind small "?"
  buttons (hover, focus or tap).
- **Links:** the address follows the settings as they change, so it can be shared or bookmarked,
  and settings can be given in it, as the Home page does when you click its chaos game
  picture. Keys: `rule` (polygon, restrict or circle), `sides`, `mid`, `center` (0 or 1),
  `jump`, `radius` (percent of the shape's size), `hole` (-1 for none, 0 for a circle, or 3, 4, 5,
  6, 8 sides; `rule=circle` means Any vertex with a circle unless `hole` says otherwise), `holeangle`
  (degrees clockwise),
  `blocked` (signed steps, like `1,-1`), `nsame`, `raw` (0 or 1), `seed`, the view `x`, `y`, `s`
  (0 to 1 across the picture, with every turned shape shrunk as much as a square), `turn` (degrees
  clockwise), and for drawing `points`, `res` (200 to 3000), `color` (white or
  vertex), `scale` (linear, log or original), `exposure` (0.25 to 6) and `labels` (0 or 1).
  Anything left out or unreadable keeps its usual value. The address the page writes has the
  shape and the seed, and drawing settings only when changed; of the view it has only the rotation.

The drawing runs in a background thread, shows a quick preview first, and then fills in the rest.
In my tests, 2 million points took about 0.12 seconds.

A change draws again only what it has to. More points are added to the ones there, fewer are a
random pick of them, and colors, brightness and vertex numbers only repaint. While a new drawing
of the same fractal starts, the picture before it stays until the new one is done or 0.4 seconds
have passed.

Another thread resizes each frame to the screen's own pixels, averaging light rather than pixel
values. Left to the browser, a grainy picture shown at 90% or 110% of its size gets a faint grid
about every 10 pixels (dots on some rows and columns stay sharp, the rest are split over two
pixels and look dimmer), and the whole picture looks darker than it is.

### How zooming stays fast

Zoomed in, almost every point of the plain chaos game lands outside the view: at x1000 on the
Sierpinski triangle, 20 seconds gave fewer than 7,000 points. Every move is
"go 1/jump of the way to vertex j", so a point lands in the view after its next few moves only if
it is in the right place now: undoing those moves one at a time turns the view into a bigger
square, and the point has to be in that square. The page finds the lists of moves whose square
meets the shape. Each step of the game then plots a point for the lists whose square the point is
in, each with the chance that the rule makes those moves next, times one constant. That draws the
same picture as the plain game, with a point or two for nearly every move at any depth.

- **Looking them up:** the lists are kept by the cell of a 96 by 96 grid the point is in and the
  rule's state (the last vertex used and how many times in a row), in tables made the first time
  the point is there.
- **Holes:** a pick that would land in the hole is skipped and picked again, so from a point x the
  next move goes to each of the n(x) vertices it can reach with chance 1/n(x). Where a cell and a
  square are clearly in or out of reach of the hole, that chance is exact. Elsewhere the table
  holds an upper bound, and the actual chance is worked out for the actual point.
- **Many copies:** where copies of the shape overlap a lot, the lists grow without end. Past 8,000
  a fair weighted sample of them is kept, each counting for as many as it stands for.
- **Even spacing:** a short trial run sets how much chance makes one point, so that a list hardly
  ever gets two points from one move, and the picks are spaced evenly from move to move. Without
  that, points landed close together too often, which made some views up to 19% darker.

The page uses the plain game when over 30% of its points land in view anyway, and for "Blocked
picks still count" when vertices times "in a row" is over 60.

Times for 2 million points at 8 zooms from x2 to x1,000,000,000, against the method before this
one (stopped at 6 seconds): the 48 examples took 0.16 seconds in the middle and 1.9 at most
(before, 0.29 and over 6), and 40 random settings, half with holes, 0.31 and 4.1 (before, 1.8 and
over 6). Checked against the plain game on 19 settings at x5 and x20: per-block differences
matched sampling noise (chi-square per block 0.93 to 1.11, against 0.90 to 1.10 between two plain
drawings). On a hexagon with a hexagon hole at x40, 80 million points against 12 million plain ones
gave 1.01 per 8 pixel block; the method before gave 4.3, with patches about a quarter too dark. Average brightness on 8 zoomed views was within 3% of the method before, about
the spread between seeds.

A zoomed drawing stops after 60 seconds if it has not reached its points by then. At full zoom out
the page draws exactly the same pixels as before zoom was added.

### 3D

The 3D version moved to its own repo, https://github.com/0danylo/chaos-game-3d, live at
https://0danylo.github.io/chaos-game-3d/.

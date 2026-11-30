"""
Fast versions of the fractals in ../fractals.py.

The loops are the same as the original, but they run as compiled code (numba)
and draw into a numpy array instead of calling pygame get_at/set_at per point.
With the same seed they give the same pixels as the original.

Each public function takes a Canvas as its first argument, then the same
arguments as the original function.
"""
from math import cos, pi, sin, sqrt

import numpy as np
from numba import njit


class Canvas:
    def __init__(self, size, bd, points, num_shades=256, seed=None):
        self.size = size  # size of the fractal
        self.bd = bd  # border
        self.w = self.h = size + 2 * bd
        self.points = points  # number of points to draw
        self.inc = 256 / num_shades  # increment when overwriting brightness
        base = ((1, 1, 1),
                (1, 0, 0), (0, 1, 0), (0, 0, 1),
                (1, 1, 0), (1, 0, 1), (0, 1, 1))
        self.clrs = np.array(base, dtype=np.float64) * self.inc
        self.seed = seed
        self.img = np.zeros((self.h, self.w, 3), dtype=np.uint8)  # rows are y

    def clear(self):
        self.img[:] = 0

    def rand(self):
        """
            One random number per loop step, like random() in the original.
            RandomState([seed]) gives the same numbers as Python's random.seed(seed).
        """
        rs = np.random.RandomState() if self.seed is None else np.random.RandomState([self.seed])
        return rs.random_sample(self.points)

    def get_reg_poly_vertices(self, n):
        size, bd, w, h = self.size, self.bd, self.w, self.h
        vertices = []
        if n == 3:
            vertices = ((bd + size / 2, bd),
                        (bd, bd + size * sqrt(3) / 2),
                        (bd + size, bd + size * sqrt(3) / 2))
        elif n == 4:
            vertices = ((bd, bd), (bd + size, bd),
                        (bd + size, bd + size), (bd, bd + size))
        else:
            for i in range(n):
                vertices.append((w / 2 + (size / 2) * cos(2 * pi * i / n - pi / 2),
                                 h / 2 + (size / 2) * sin(2 * pi * i / n - pi / 2)))
        return np.array(vertices, dtype=np.float64)

    def args(self):
        """ Values every kernel needs. """
        return self.img, self.rand(), self.clrs, 256 - self.inc


def normalize_brightness(cv, new_max=255):
    """
        Scale the brightness so the brightest pixel becomes new_max.
        Same as the grayscale version the saved images were made with.
    """
    bd, size = cv.bd, cv.size
    max_br = _normalize(cv.img[bd:size + bd, bd:size + bd], new_max)
    print(max_br)


@njit(cache=True)
def _normalize(region, new_max):
    max_br = 0
    for y in range(region.shape[0]):
        for x in range(region.shape[1]):
            for c in range(3):
                if region[y, x, c] > max_br:
                    max_br = region[y, x, c]
    if max_br == 0:
        return max_br

    for y in range(region.shape[0]):
        for x in range(region.shape[1]):
            if region[y, x, 0] > 0 or region[y, x, 1] > 0 or region[y, x, 2] > 0:
                for c in range(3):
                    # pygame truncates float colors, so truncate here too
                    region[y, x, c] = int(region[y, x, c] * new_max / max_br)
    return max_br


"""
    Kernels. These mirror the loops in ../fractals.py one to one.
    Vertices are tracked by index instead of by coordinate tuple,
    which is the same thing because all vertices are different.
"""


@njit(cache=True)
def _draw_pt(img, px, py, clrs, n, limit):
    x = int(px)
    y = int(py)
    for c in range(3):
        v = img[y, x, c]
        if v < limit:
            img[y, x, c] = v + int(clrs[n, c])
        elif v == limit:
            img[y, x, c] = 255


@njit(cache=True)
def _basic_fractal(img, rand, clrs, limit, vertices, jump, clr):
    n = vertices.shape[0]
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * n)
        px = px + (vertices[j, 0] - px) / jump
        py = py + (vertices[j, 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _avoiding_center_circle(img, rand, clrs, limit, vertices, r, jump, clr, cx, cy):
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * 4)
        nx = px + (vertices[j, 0] - px) / jump
        ny = py + (vertices[j, 1] - py) / jump
        if (nx - cx) ** 2 + (ny - cy) ** 2 < r ** 2:
            continue  # point goes back to where it was
        px = nx
        py = ny
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _restricted_fractal_2(img, rand, clrs, limit, vertices, sides, jump, clr):
    q0 = 0
    q1 = 0
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        # like the original, the queue moves even if this pick is rejected
        q0 = q1
        q1 = j
        if q0 == q1 or q0 == (j + 1) % sides:
            continue
        px = px + (vertices[q1, 0] - px) / jump
        py = py + (vertices[q1, 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _no_neighbors_n_away_cw(img, rand, clrs, limit, vertices, sides, n, jump, clr):
    last = 0
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        if last == (j + n) % sides:
            continue
        last = j
        px = px + (vertices[j, 0] - px) / jump
        py = py + (vertices[j, 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _no_cw_neighbors_2(img, rand, clrs, limit, vertices, sides, jump, clr):
    last = 0
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        if last == (j + 1) % sides or last == (j + 2) % sides:
            continue
        last = j
        px = px + (vertices[j, 0] - px) / jump
        py = py + (vertices[j, 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _all_same(q):
    for k in range(1, q.shape[0]):
        if q[k] != q[0]:
            return False
    return True


@njit(cache=True)
def _push(q, j):
    for k in range(q.shape[0] - 1):
        q[k] = q[k + 1]
    q[q.shape[0] - 1] = j


@njit(cache=True)
def _no_repeats_if_last_n_same(img, rand, clrs, limit, vertices, sides, n, jump, clr):
    q = np.zeros(n, dtype=np.int64)
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        if _all_same(q) and q[n - 1] == j:
            continue
        _push(q, j)
        # like the original, this moves toward the oldest vertex in the queue
        px = px + (vertices[q[0], 0] - px) / jump
        py = py + (vertices[q[0], 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _no_neighbors_if_last_n_same(img, rand, clrs, limit, vertices, sides, n, jump, clr):
    q = np.zeros(n, dtype=np.int64)
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        if _all_same(q) and (q[0] == (j + 1) % sides or q[0] == (j - 1) % sides):
            continue
        _push(q, j)
        px = px + (vertices[q[n - 1], 0] - px) / jump
        py = py + (vertices[q[n - 1], 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


@njit(cache=True)
def _no_cw_neighbor_if_last_n_same(img, rand, clrs, limit, vertices, sides, n, jump, clr):
    q = np.zeros(n, dtype=np.int64)
    px = vertices[0, 0]
    py = vertices[0, 1]
    for i in range(rand.shape[0]):
        j = int(rand[i] * sides)
        if _all_same(q) and q[0] == (j + 1) % sides:
            continue
        _push(q, j)
        px = px + (vertices[q[n - 1], 0] - px) / jump
        py = py + (vertices[q[n - 1], 1] - py) / jump
        _draw_pt(img, px, py, clrs, 0 if clr == 0 else j + 1, limit)


"""
    Public functions, same names and arguments as ../fractals.py
"""


def basic_fractal(cv, vertices, jump, clr=0):
    _basic_fractal(*cv.args(), np.asarray(vertices, dtype=np.float64), float(jump), clr)


def nflake(cv, n, jump, clr=0):
    basic_fractal(cv, cv.get_reg_poly_vertices(n), jump, clr)


def perfect_nflake(cv, sides, clr=0):
    nflake(cv, sides, 3 / sides + 1, clr)


def carpet(cv, jump, clr=0):
    bd, size = cv.bd, cv.size
    vertices = ((bd, bd), (bd + size, bd), (bd, bd + size), (bd + size, bd + size),
                (bd + size / 2, bd), (bd + size / 2, bd + size),
                (bd, bd + size / 2), (bd + size, bd + size / 2))
    basic_fractal(cv, vertices, jump, clr)


def vicsek(cv, jump, clr=0):
    bd, size = cv.bd, cv.size
    vertices = ((bd, bd), (bd + size, bd), (bd, bd + size), (bd + size, bd + size),
                (cv.w / 2, cv.h / 2))
    basic_fractal(cv, vertices, jump, clr)


def avoiding_center_circle(cv, r, jump, clr=0):
    _avoiding_center_circle(*cv.args(), cv.get_reg_poly_vertices(4), r, float(jump), clr, cv.w / 2, cv.h / 2)


"""
    the current vertex cannot be chosen in the next iteration and the next vertex cannot be the previous vertex
"""


def restricted_fractal_2(cv, sides, jump, clr=0):
    _restricted_fractal_2(*cv.args(), cv.get_reg_poly_vertices(sides), sides, float(jump), clr)


"""
    the current vertex cannot be n places away (clockwise) from the previously chosen vertex
"""


def no_neighbors_n_away_cw(cv, sides, n, jump, clr=0):
    _no_neighbors_n_away_cw(*cv.args(), cv.get_reg_poly_vertices(sides), sides, n, float(jump), clr)


"""
    the next vertex cannot be one or two places away (clockwise)
"""


def no_cw_neighbors_2(cv, sides, jump, clr=0):
    _no_cw_neighbors_2(*cv.args(), cv.get_reg_poly_vertices(sides), sides, float(jump), clr)


"""
    the currently chosen vertex cannot be the same as the previously chosen vertex if the n previously chosen vertices are the same.
"""


def no_repeats_if_last_n_same(cv, sides, n, jump, clr=0):
    _no_repeats_if_last_n_same(*cv.args(), cv.get_reg_poly_vertices(sides), sides, n, float(jump), clr)


"""
    the currently chosen vertex cannot be one place away from the previously chosen vertex if the n previously chosen vertices are the same.
"""


def no_neighbors_if_last_n_same(cv, sides, n, jump, clr=0):
    _no_neighbors_if_last_n_same(*cv.args(), cv.get_reg_poly_vertices(sides), sides, n, float(jump), clr)


"""
    the currently chosen vertex cannot be one place away (clockwise) from the previously chosen vertex if the n previously chosen vertices are the same.
"""


def no_cw_neighbor_if_last_n_same(cv, sides, n, jump, clr=0):
    _no_cw_neighbor_if_last_n_same(*cv.args(), cv.get_reg_poly_vertices(sides), sides, n, float(jump), clr)

"""
Runs the original code in ../main.py and ../fractals.py with given settings,
without editing those files. Used by compare.py.

Two things are swapped in:
  - size, points and the window, so both versions use the same settings
  - normalize_brightness: the grayscale version from the commit that made
    ../images (the current one sets blue to 255 on every lit pixel)
"""
import argparse
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # find the original main.py and fractals.py first
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')  # no real window needed
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import pygame  # noqa: E402

# Importing fractals first runs main.py as the module "main", the same way
# it happens when you run "python main.py".
import fractals as F  # noqa: E402
import main as M  # noqa: E402


def normalize_brightness(new_max=255):
    """ From commit bd2b1f0, the code the saved images were made with. """
    window, bd, size = M.window, M.bd, M.size
    max_br = 0
    for y in range(bd, size + bd):
        for x in range(bd, size + bd):
            cur_clr = window.get_at((x, y))
            pt_br = max(cur_clr[0], cur_clr[1], cur_clr[2])
            if pt_br > max_br:
                max_br = pt_br

    print(max_br, file=sys.stderr)

    for y in range(bd, size + bd):
        for x in range(bd, size + bd):
            cur_clr = window.get_at((x, y))
            pt_br = max(cur_clr[0], cur_clr[1], cur_clr[2])
            if pt_br > 0:
                window.set_at((x, y), (cur_clr[0] * new_max / max_br,
                                       cur_clr[1] * new_max / max_br,
                                       cur_clr[2] * new_max / max_br))


def get_fractal_list():
    """ The list inside the original main(), copied as is. """
    from fractals import (nflake, carpet, vicsek, avoiding_center_circle, no_neighbors_n_away_cw,
                          no_repeats_if_last_n_same, no_neighbors_if_last_n_same,
                          no_cw_neighbor_if_last_n_same, restricted_fractal_2, no_cw_neighbors_2)
    return [
        [nflake, 3, 2], [nflake, 3, 2.8], [nflake, 4, 2.25], [nflake, 5, 2], [nflake, 6, 1.8], [carpet, 1.5, 0],
        [vicsek, 1.5, 0], [avoiding_center_circle, 100, 1.9], [avoiding_center_circle, 100, 2],
        [avoiding_center_circle, 100, 2.5], [no_neighbors_n_away_cw, 3, 1, 2.667], [no_neighbors_n_away_cw, 4, 2, 2],
        [no_neighbors_n_away_cw, 5, 1, 2], [no_neighbors_n_away_cw, 5, 2, 2], [no_repeats_if_last_n_same, 4, 2, 2],
        [no_repeats_if_last_n_same, 5, 1, 1.69], [no_repeats_if_last_n_same, 5, 1, 2.59],
        [no_repeats_if_last_n_same, 6, 1, 1.7], [no_repeats_if_last_n_same, 6, 4, 2],
        [no_neighbors_if_last_n_same, 4, 2, 2], [no_neighbors_if_last_n_same, 4, 2, 2.6],
        [no_neighbors_if_last_n_same, 4, 3, 2.6], [no_neighbors_if_last_n_same, 4, 2, 3.15],
        [no_neighbors_if_last_n_same, 5, 2, 2], [no_neighbors_if_last_n_same, 5, 2, 2.6],
        [no_neighbors_if_last_n_same, 6, 1, 2], [no_neighbors_if_last_n_same, 6, 2, 2],
        [no_cw_neighbor_if_last_n_same, 4, 2, 2], [no_cw_neighbor_if_last_n_same, 5, 10, 2],
        [no_cw_neighbor_if_last_n_same, 6, 1, 1.5], [no_cw_neighbor_if_last_n_same, 6, 1, 1.8],
        [no_cw_neighbor_if_last_n_same, 6, 1, 1.9], [no_cw_neighbor_if_last_n_same, 6, 1, 2],
        [no_cw_neighbor_if_last_n_same, 6, 10, 1.85], [no_cw_neighbor_if_last_n_same, 8, 10, 1.7],
        [restricted_fractal_2, 3, 2], [restricted_fractal_2, 3, 2.8], [restricted_fractal_2, 4, 2.25],
        [restricted_fractal_2, 5, 2], [restricted_fractal_2, 6, 1.8], [no_cw_neighbors_2, 4, 2.615],
        [no_cw_neighbors_2, 4, 3.15], [no_cw_neighbors_2, 5, 1.97], [no_cw_neighbors_2, 5, 2.24],
        [no_cw_neighbors_2, 5, 2.42], [no_cw_neighbors_2, 6, 1.7], [no_cw_neighbors_2, 6, 2],
        [no_cw_neighbors_2, 6, 2.2], [no_cw_neighbors_2, 8, 1.8], [avoiding_center_circle, 200, 2.5]
    ]


def use_settings(size, points):
    w = size + 2 * M.bd
    window = pygame.display.set_mode((w, w))
    # fractals.py copied these names from main.py, so set them in both
    for mod in (M, F):
        mod.size = size
        mod.w = mod.h = w
        mod.points = points
        mod.window = window


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--size', type=int, required=True)
    parser.add_argument('--points', type=int, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--only', type=int, nargs='*')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    use_settings(args.size, args.points)
    fractals = get_fractal_list()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for i in (args.only if args.only else range(len(fractals))):
        fractal = fractals[i]
        M.window.fill(M.bg_clr)
        random.seed(args.seed)
        initial = time.perf_counter()

        fractal[0](*fractal[1:])
        normalize_brightness()

        took = time.perf_counter() - initial
        pygame.image.save(M.window, out / f'fractal{i}.png')
        print(f'fractal{i} {took:.6f}', flush=True)


if __name__ == '__main__':
    main()

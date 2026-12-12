"""
Fast version of ../main.py. Same settings and fractal list.

Run all fractals:        python main.py
Run some of them:        python main.py --only 0 5 36
Smaller and quicker:     python main.py --size 950 --points 1000000
Same result every time:  python main.py --seed 0
"""
import argparse
import time
from pathlib import Path

from PIL import Image

from fractals import *

size = 3950  # size of the fractal
bd = 25  # border
num_shades = 256  # the precision of the brightness
points = 2 * pow(10, 7)  # number of points to draw

fractals = [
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


def draw(cv, index):
    """ Draw one fractal from the list onto the canvas. Returns the time it took in seconds. """
    fractal = fractals[index]
    cv.clear()
    initial = time.perf_counter()
    fractal[0](cv, *fractal[1:])
    normalize_brightness(cv)
    return time.perf_counter() - initial


def save(cv, path):
    Image.fromarray(cv.img).save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--size', type=int, default=size)
    parser.add_argument('--points', type=float, default=points)
    parser.add_argument('--seed', type=int, default=None)
    parser.add_argument('--only', type=int, nargs='*', help='indexes into the fractal list')
    parser.add_argument('--out', default='images')
    args = parser.parse_args()

    cv = Canvas(args.size, bd, int(args.points), num_shades, args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for i in (args.only if args.only else range(len(fractals))):
        took = draw(cv, i)
        print(f'fractal{i}: {took:.3f}s')
        save(cv, out / f'fractal{i}.png')


if __name__ == '__main__':
    main()

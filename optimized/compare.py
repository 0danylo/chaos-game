"""
Draws every fractal in the list with the original code and the optimized code,
using the same settings and the same random seed, then checks that the
pictures match and writes the timings.

Default settings are the ones the saved images in ../images were made with
(950 px, 1 million points). Output goes to comparison/.

    python compare.py
    python compare.py --size 3950 --points 20000000 --only 0 36
"""
import argparse
import contextlib
import io
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import main as opt
from fractals import Canvas

HERE = Path(__file__).resolve().parent


def warm_up():
    """ Compile every kernel once so the timings below don't include it. """
    start = time.perf_counter()
    cv = Canvas(50, opt.bd, 100, opt.num_shades, seed=0)
    with contextlib.redirect_stdout(io.StringIO()):
        for i in range(len(opt.fractals)):
            opt.draw(cv, i)
    return time.perf_counter() - start


def run_original(args, indexes, out):
    cmd = [sys.executable, str(HERE / 'run_original.py'), '--size', str(args.size),
           '--points', str(int(args.points)), '--seed', str(args.seed), '--out', str(out),
           '--only', *map(str, indexes)]
    times = {}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as p:
        for line in p.stdout:
            name, took = line.split()
            i = int(name.removeprefix('fractal'))
            times[i] = float(took)
            print(f'original  fractal{i}: {times[i]:.3f}s', flush=True)
    if p.returncode != 0:
        raise SystemExit('original code failed')
    return times


def run_optimized(args, indexes, out):
    cv = Canvas(args.size, opt.bd, int(args.points), opt.num_shades, args.seed)
    times = {}
    for i in indexes:
        times[i] = opt.draw(cv, i)
        opt.save(cv, out / f'fractal{i}.png')
        print(f'optimized fractal{i}: {times[i]:.3f}s', flush=True)
    return times


def make_sheet(out, indexes, thumb=120, per_row=5):
    """ One image with original and optimized next to each other for every fractal. """
    gap, label = 12, 16
    cell_w, cell_h = 2 * thumb + gap, thumb + label
    rows = (len(indexes) + per_row - 1) // per_row
    sheet = Image.new('RGB', (per_row * cell_w, rows * cell_h), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for k, i in enumerate(indexes):
        x, y = (k % per_row) * cell_w, (k // per_row) * cell_h
        for col, version in enumerate(('original', 'optimized')):
            im = Image.open(out / version / f'fractal{i}.png').convert('RGB').resize((thumb, thumb))
            sheet.paste(im, (x + col * thumb, y))
        draw.text((x + 2, y + thumb + 2), f'{i}: original | optimized', fill='white')
    sheet.save(out / 'side_by_side.png')


def describe(fractal):
    return f'{fractal[0].__name__}({", ".join(map(str, fractal[1:]))})'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--size', type=int, default=950)
    parser.add_argument('--points', type=float, default=10 ** 6)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--only', type=int, nargs='*')
    parser.add_argument('--out', default=str(HERE / 'comparison'))
    args = parser.parse_args()

    indexes = args.only if args.only else list(range(len(opt.fractals)))
    out = Path(args.out)
    (out / 'original').mkdir(parents=True, exist_ok=True)
    (out / 'optimized').mkdir(parents=True, exist_ok=True)

    compile_time = warm_up()
    print(f'compile: {compile_time:.1f}s')
    t_opt = run_optimized(args, indexes, out / 'optimized')
    t_orig = run_original(args, indexes, out / 'original')

    rows = []
    for i in indexes:
        a = np.asarray(Image.open(out / 'original' / f'fractal{i}.png').convert('RGB')).astype(int)
        b = np.asarray(Image.open(out / 'optimized' / f'fractal{i}.png').convert('RGB')).astype(int)
        diff = int((a != b).any(axis=2).sum())
        rows.append((i, describe(opt.fractals[i]), t_orig[i], t_opt[i], diff))

    total_orig = sum(r[2] for r in rows)
    total_opt = sum(r[3] for r in rows)
    same = sum(r[4] == 0 for r in rows)
    lines = [
        '# Original vs optimized',
        '',
        f'Settings: size {args.size}, {int(args.points):,} points, seed {args.seed}.',
        'Both versions use the same random numbers, so the pictures should match pixel for pixel.',
        '',
        f'- Identical pictures: {same} of {len(rows)}',
        f'- Total time: original {total_orig:.1f}s, optimized {total_opt:.2f}s '
        f'({total_orig / total_opt:.0f}x faster)',
        '- Not counted: the first time the optimized version runs, numba spends a few seconds '
        'compiling it, then caches the result in __pycache__.',
        '',
        '| # | fractal | original | optimized | faster | different pixels |',
        '|---|---|---|---|---|---|',
    ]
    for i, name, a, b, diff in rows:
        lines.append(f'| {i} | `{name}` | {a:.2f}s | {b:.3f}s | {a / b:.0f}x | {diff} |')
    make_sheet(out, indexes)
    (out / 'results.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines[:9]))


if __name__ == '__main__':
    main()

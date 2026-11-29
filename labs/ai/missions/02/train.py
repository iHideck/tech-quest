"""data.csv の点に、原点を通る直線 時間 = w × 大きさ を当てはめる（勾配降下）。

学習率と回数は config.toml で決める。
使い方: python3 train.py          1 回ごとの w と誤差を出す
        python3 train.py --quiet  最後の誤差だけを出す（発散したら inf）
"""

import csv
import math
import sys
import tomllib

MAX_STEPS = 20


def load(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [float(r["大きさ"]) for r in rows], [float(r["時間"]) for r in rows]


def mse(w, xs, ys):
    return sum((w * x - y) ** 2 for x, y in zip(xs, ys, strict=True)) / len(xs)


def slope(w, xs, ys):
    return sum(2 * (w * x - y) * x for x, y in zip(xs, ys, strict=True)) / len(xs)


def goal(xs, ys):
    """目標の誤差。いちばん良い w のときの誤差の 1.05 倍"""
    best = sum(x * y for x, y in zip(xs, ys, strict=True)) / sum(x * x for x in xs)
    return mse(best, xs, ys) * 1.05


def descend(xs, ys, lr, steps, show=False):
    """w = 0 から steps 回下り、最後の誤差を返す。発散したら inf"""
    w = 0.0
    error = mse(w, xs, ys)
    for step in range(1, steps + 1):
        w = w - lr * slope(w, xs, ys)
        error = mse(w, xs, ys) if abs(w) < 1e100 else math.inf
        if show:
            print(f"{step:2d} 回目  w = {w:.4g}  誤差 = {error:.4g}")
        if math.isinf(error):
            break
    return error


if __name__ == "__main__":
    with open("config.toml", "rb") as f:
        config = tomllib.load(f)
    xs, ys = load("data.csv")
    quiet = "--quiet" in sys.argv
    error = descend(xs, ys, config["learning_rate"], config["steps"], show=not quiet)
    if quiet:
        print(f"{error:.6g}")
    else:
        print(f"最後の誤差: {error:.4g}（目標: {goal(xs, ys):.4g} 以下）")

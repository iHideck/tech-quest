"""誤差の谷（直線の傾き w と、誤差の関係）を描く。

学習率を付けると、w = 0 から勾配降下で 9 回下った道も、何回目かの数字で描く。
使い方: python3 valley.py [学習率]
"""

import csv
import sys
from pathlib import Path

import plotext as plt

with open(Path(__file__).with_name("transfer.csv"), encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
xs = [float(r["大きさ"]) for r in rows]
ys = [float(r["時間"]) for r in rows]
LEFT, RIGHT = 0, 16


def mse(w):
    return sum((w * x - y) ** 2 for x, y in zip(xs, ys, strict=True)) / len(xs)


def slope(w):
    return sum(2 * (w * x - y) * x for x, y in zip(xs, ys, strict=True)) / len(xs)


fig = plt.figure
fig.theme("simple")
fig.plot_size(60, 18)
ws = [LEFT + i * 0.1 for i in range((RIGHT - LEFT) * 10 + 1)]
valley = fig.signal(ws, [mse(w) for w in ws], marker="·")
valley.lines()
fig.draw(valley)
title = "誤差の谷"
outside = 0
if len(sys.argv) > 1:
    lr = float(sys.argv[1])
    title = f"学習率 {lr} で下った道（数字は何回目か）"
    w = 0.0
    for step in range(1, 10):
        w = w - lr * slope(w)
        if LEFT <= w <= RIGHT:
            fig.draw(fig.signal([w], [mse(w)], marker=str(step)))
        else:
            outside += 1
fig.title(title)
fig.label("w", axis="x")
fig.label("誤差", axis="y")
fig.show()
if outside:
    print(f"9 回のうち {outside} 回は、谷の外（w が {LEFT}〜{RIGHT} の外）に飛び出しました")

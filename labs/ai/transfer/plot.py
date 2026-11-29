"""転送の記録を散布図にする。w を付けると、直線 時間 = w × 大きさ も引く。

使い方: python3 plot.py [w]
"""

import csv
import sys
from pathlib import Path

import plotext as plt

with open(Path(__file__).with_name("transfer.csv"), encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
xs = [float(r["大きさ"]) for r in rows]
ys = [float(r["時間"]) for r in rows]

fig = plt.figure
fig.theme("simple")
fig.plot_size(60, 18)
title = "o 測った記録"
if len(sys.argv) > 1:
    w = float(sys.argv[1])
    sizes = [i * 0.1 for i in range(66)]
    line = fig.signal(sizes, [w * s for s in sizes], marker="·")
    line.lines()
    fig.draw(line)
    title += f"   · 時間 = {w:g} × 大きさ"
fig.draw(fig.signal(xs, ys, marker="o"))
fig.title(title)
fig.label("大きさ (GB)", axis="x")
fig.label("時間 (秒)", axis="y")
fig.show()

#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cat >"$WORK_DIR/robot.py" <<'PY'
"""倉庫ロボットの頭脳。warehouse.py が Filter・GAINS・plan を読みこんで使う。"""

import heapq
import math
import statistics
from pathlib import Path

# 03 PID のゲイン。重力のように押し続ける力が無いので、I は使わない
GAINS = {"kp": 20.0, "ki": 0.0, "kd": 20.0}

# 02 校正。1.000 m の所で測った値から、かたよりとばらつきを出す
CALIB = [float(v) for v in Path(__file__).with_name("calib.csv").read_text().split()]
BIAS = statistics.mean(CALIB) - 1.000
R = statistics.variance(CALIB)
DT = 0.1
Q = (0.05 * DT) ** 2


class Filter:
    """02 カルマンフィルター。止まる所までの距離の見積もりを返す。"""

    def __init__(self):
        self.x = None
        self.p = None

    def update(self, z, speed):
        z = z - BIAS
        if self.x is None:
            self.x, self.p = z, R
            return self.x
        self.x += speed * DT
        self.p += Q
        k = self.p / (self.p + R)
        self.x += k * (z - self.x)
        self.p *= 1 - k
        return self.x


STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上・下・左・右


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def plan(grid, start, goal):
    """04 経路計画（A*）。(道のマスの並び, 調べたマス) を返す。"""
    frontier = [(heuristic(start, goal), start)]
    cost = {start: 0}
    came_from = {start: None}
    visited = set()
    while frontier:
        _, cell = heapq.heappop(frontier)
        if cell in visited:
            continue
        visited.add(cell)
        if cell == goal:
            break
        for dr, dc in STEPS:
            nxt = (cell[0] + dr, cell[1] + dc)
            if grid[nxt[0]][nxt[1]] == "#":
                continue
            new_cost = cost[cell] + 1
            if new_cost < cost.get(nxt, math.inf):
                cost[nxt] = new_cost
                came_from[nxt] = cell
                heapq.heappush(frontier, (new_cost + heuristic(nxt, goal), nxt))
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1], visited
PY

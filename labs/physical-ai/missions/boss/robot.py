"""倉庫ロボットの頭脳。warehouse.py が Filter・GAINS・plan を読みこんで使う。

前の担当者のメモ: 形だけ作った。まだ一度も、本物の倉庫で走らせていない。
"""

import heapq
import math

# 03 PID のゲイン。止まる所までの残りの距離を、誤差として使う
GAINS = {"kp": 30.0, "ki": 0.0, "kd": 0.0}


class Filter:
    """02 距離センサーのフィルター。止まる所までの距離の見積もりを返す。"""

    def update(self, z, speed):
        # z: 距離センサーの値 [m]。speed: 車輪から出した、残りの距離が増える速さ [m/s]
        return z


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
            if not (0 <= nxt[0] < len(grid) and 0 <= nxt[1] < len(grid[0])):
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

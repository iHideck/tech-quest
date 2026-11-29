"""ダイクストラ法。スタートから近い順にマスを調べ、ゴールまでの最短の道を探す。"""

import heapq
import math

STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上・下・左・右


def plan(grid, start, goal):
    frontier = [(0, start)]  # (優先度, マス)。優先度の小さいマスから取り出す
    cost = {start: 0}  # スタートから、そのマスまでの道のり
    came_from = {start: None}  # そのマスへ、どのマスから来たか
    visited = set()  # 調べ終えたマス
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
                heapq.heappush(frontier, (new_cost, nxt))
    return trace(came_from, goal), visited


def trace(came_from, goal):
    """ゴールから、来たマスを逆にたどって道にする。"""
    if goal not in came_from:
        return []
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]

"""貪欲法。ゴールに近そうなマスから順に調べる。速いが、最短とはかぎらない。"""

import heapq
import math

STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上・下・左・右


def distance(a, b):
    """壁を気にせずに、上下左右に歩いたときの道のり（マンハッタン距離）。"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def plan(grid, start, goal):
    frontier = [(distance(start, goal), start)]  # (優先度, マス)。優先度の小さいマスから取り出す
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
                heapq.heappush(frontier, (distance(nxt, goal), nxt))
    return trace(came_from, goal), visited


def trace(came_from, goal):
    """ゴールから、来たマスを逆にたどって道にする。"""
    if goal not in came_from:
        return []
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]

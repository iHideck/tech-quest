#!/usr/bin/env bash
# 採点に使う倉庫の地図の種を毎回 5 つ選び、ダイクストラ法のままの astar.py を置く
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
shuf -i 1000-99999 -n 5 | paste -sd, - >"$secret/seeds"

cat >"$WORK_DIR/astar.py" <<'PY'
"""A*。ダイクストラ法の優先度に、ゴールまでの道のりの見積もりを足す。

今の中身は、ダイクストラ法のままです。heuristic と、優先度を決める 2 か所を直しましょう。
"""

import heapq
import math

STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上・下・左・右


def heuristic(a, b):
    """マス a からマス b までの道のりの見積もり。本当の道のりより大きくしない。"""
    return 0


def plan(grid, start, goal):
    frontier = [(0, start)]  # (優先度, マス)。ここを直す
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
                heapq.heappush(frontier, (new_cost, nxt))  # ここを直す
    return trace(came_from, goal), visited


def trace(came_from, goal):
    """ゴールから、来たマスを逆にたどって道にする。"""
    if goal not in came_from:
        return []
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    return path[::-1]
PY
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"

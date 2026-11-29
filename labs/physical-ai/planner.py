"""倉庫の地図の上で、経路を探すプログラムを動かして描く（レッスン 04）。

使い方:
  python3 planner.py <経路計画.py> [--seed N]       地図と、見つけた道と、調べたマスを描く
  python3 planner.py <経路計画.py> --grade N,N,...   いくつもの地図で採点する

経路計画のファイルには plan(grid, start, goal) を書く。grid は文字列の並びで、"#" が壁。
start と goal は (行, 列)。返す値は (道のマスの並び, 調べたマスの集まり)。
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

import kit

WIDTH, HEIGHT = 50, 15
STEPS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
# 採点で、ダイクストラ法に比べて、調べたマスをこの割合より少なくする
EFFORT_GOAL = 0.95

Cell = tuple[int, int]


@dataclass(frozen=True)
class Floor:
    grid: tuple[str, ...]
    start: Cell
    goal: Cell


def generate(seed: int) -> Floor:
    """まわりを壁で囲み、すき間のある仕切りと、棚を置いた地図を作る。"""
    rng = random.Random(seed)
    while True:
        grid = (
            [["#"] * WIDTH]
            + [["#"] + ["."] * (WIDTH - 2) + ["#"] for _ in range(HEIGHT - 2)]
            + [["#"] * WIDTH]
        )
        for x in sorted(rng.sample(range(8, WIDTH - 8, 4), 3)):
            doors = rng.sample(range(1, HEIGHT - 2), 2)
            for y in range(1, HEIGHT - 1):
                if all(abs(y - door) > 1 for door in doors):
                    grid[y][x] = "#"
        for _ in range(14):
            h, w = rng.randint(1, 3), rng.randint(2, 6)
            y, x = rng.randint(1, HEIGHT - 1 - h), rng.randint(4, WIDTH - 5 - w)
            for r in range(y, y + h):
                for c in range(x, x + w):
                    grid[r][c] = "#"
        start = (rng.randint(1, HEIGHT - 2), rng.randint(1, 2))
        goal = (rng.randint(1, HEIGHT - 2), rng.randint(WIDTH - 3, WIDTH - 2))
        floor = Floor(tuple("".join(row) for row in grid), start, goal)
        if all(floor.grid[r][c] == "." for r, c in (start, goal)) and shortest(floor):
            return floor


def shortest(floor: Floor) -> int | None:
    """幅優先で、スタートからゴールまでの最短の歩数を数える。採点の答え合わせに使う。"""
    steps = {floor.start: 0}
    queue = deque([floor.start])
    while queue:
        cell = queue.popleft()
        if cell == floor.goal:
            return steps[cell]
        for dr, dc in STEPS:
            nxt = (cell[0] + dr, cell[1] + dc)
            if floor.grid[nxt[0]][nxt[1]] != "#" and nxt not in steps:
                steps[nxt] = steps[cell] + 1
                queue.append(nxt)
    return None


def problem(floor: Floor, path) -> str | None:
    """道が、スタートからゴールまで、壁を通らずに 1 マスずつつながっているかを確かめる。"""
    if not path:
        return "道が空です。ゴールまでの道が見つかっていません"
    cells = [tuple(cell) for cell in path]
    if cells[0] != floor.start or cells[-1] != floor.goal:
        return "道が、スタートで始まりゴールで終わっていません"
    for a, b in zip(cells, cells[1:], strict=False):
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            return f"{a} から {b} へ、1 マスずつ進んでいません"
    walls = [cell for cell in cells if floor.grid[cell[0]][cell[1]] == "#"]
    if walls:
        return f"道が壁 {walls[0]} を通っています"
    return None


def render(floor: Floor, path, visited) -> list[str]:
    grid = [[" " if ch == "." else ch for ch in row] for row in floor.grid]
    for r, c in visited:
        grid[r][c] = "."
    for r, c in path:
        if floor.grid[r][c] != "#":
            grid[r][c] = "*"
    for (r, c), mark in ((floor.start, "S"), (floor.goal, "G")):
        grid[r][c] = mark
    return ["".join(row) for row in grid]


def search(plan, floor: Floor) -> tuple[list[Cell], set[Cell]]:
    result = plan(list(floor.grid), floor.start, floor.goal)
    if not (isinstance(result, tuple) and len(result) == 2):
        raise ValueError("plan は (道, 調べたマス) の 2 つを返します")
    path, visited = result
    return [tuple(cell) for cell in path], {tuple(cell) for cell in visited}


def show(plan, floor: Floor) -> None:
    path, visited = search(plan, floor)
    print("\n".join(render(floor, path, visited)))
    print("S スタート　G ゴール　* 見つけた道　. 調べたマス　# 壁")
    trouble = problem(floor, path)
    if trouble:
        print(f"❌ {trouble}")
        return
    best = shortest(floor)
    verdict = "最短です" if len(path) - 1 == best else f"最短は {best} 歩です"
    print(f"道のり {len(path) - 1} 歩（{verdict}）　調べたマス {len(visited)}")


def grade(plan, seeds: list[int]) -> int:
    (baseline,) = kit.load(str(Path(__file__).with_name("dijkstra.py")), "plan")
    ok = True
    mine = base = 0
    for number, seed in enumerate(seeds, start=1):
        floor = generate(seed)
        path, visited = search(plan, floor)
        reference = len(baseline(list(floor.grid), floor.start, floor.goal)[1])
        mine, base = mine + len(visited), base + reference
        trouble = problem(floor, path)
        best = shortest(floor)
        if trouble is None and len(path) - 1 != best:
            trouble = f"道のり {len(path) - 1} 歩は、最短の {best} 歩より長いです"
        ok = ok and trouble is None
        head = f"地図 {number}（--seed {seed}）"
        if trouble:
            print(f"❌ {head}: {trouble}")
        else:
            effort = f"調べたマス {len(visited)}（ダイクストラ法 {reference}）"
            print(f"✅ {head}: 最短 {best} 歩　{effort}")
    ratio = mine / base
    efficient = ratio < EFFORT_GOAL
    mark = "✅" if efficient else "❌"
    print(
        f"\n{mark} 調べたマスは、ダイクストラ法の {ratio:.0%} でした"
        f"（目標は {EFFORT_GOAL:.0%} より少なく）"
    )
    return 0 if ok and efficient else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="倉庫の地図で経路を探すプログラムを動かす")
    parser.add_argument("planner", help="plan(grid, start, goal) を書いた Python のファイル")
    parser.add_argument("--seed", type=int, default=1, help="地図の形を決める種")
    parser.add_argument("--grade", help="採点に使う地図の種（カンマ区切り）")
    args = parser.parse_args(argv)
    (plan,) = kit.load(args.planner, "plan")
    with kit.blame(args.planner):
        if args.grade:
            return grade(plan, [int(seed) for seed in args.grade.split(",")])
        show(plan, generate(args.seed))
    return 0


if __name__ == "__main__":
    sys.exit(main())

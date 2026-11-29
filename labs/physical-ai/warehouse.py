"""倉庫ロボットのシミュレーター（ボス戦）。

ロボットは、出荷口から棚へ荷物を取りに行き、出荷口へ運ぶ。これを 3 回くり返す。
道は robot.py の plan で探し、曲がり角ごとの区間に分ける。区間ごとに、止まる所までの
距離をセンサーで測り、robot.py の Filter で見積もり、GAINS の PID で止まる。

使い方:
  python3 warehouse.py <robot.py> [--seed N] [--bias かたより]
  python3 warehouse.py <robot.py> --grade N,N,... --bias かたより
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass

import kit
from planner import problem as path_problem

DT = 0.1
MASS = 20.0
MAX_FORCE = 40.0
DRAG = 10.0
NOISE = 0.08
SPEED_NOISE = 0.05
STOP_ERROR = 0.15
OVERSHOOT = 0.4
SETTLE = 0.5
SEGMENT_LIMIT = 30.0
WIDTH, HEIGHT = 24, 11
STEPS = {(-1, 0): "北", (1, 0): "南", (0, -1): "西", (0, 1): "東"}

Cell = tuple[int, int]


@dataclass(frozen=True)
class Warehouse:
    grid: tuple[str, ...]
    dock: Cell
    shelves: tuple[Cell, ...]


@dataclass(frozen=True)
class Floor:
    """planner.problem が読む形。"""

    grid: tuple[str, ...]
    start: Cell
    goal: Cell


class Crash(Exception):
    """ロボットが止まった。理由を 1 行で伝える。"""


def generate(seed: int) -> Warehouse:
    """3 段の棚と通路がある倉庫。通路には荷物の山があり、荷物は棚に面したマスに置く。"""
    rng = random.Random(seed)
    while True:
        grid = [["#"] * WIDTH] + [["#"] + ["."] * (WIDTH - 2) + ["#"] for _ in range(HEIGHT - 2)]
        grid.append(["#"] * WIDTH)
        for top in (2, 5, 8):
            c = rng.randint(3, 5)
            while c < WIDTH - 3:
                length = rng.randint(4, 7)
                for col in range(c, min(c + length, WIDTH - 3)):
                    grid[top][col] = grid[top + 1][col] = "#"
                c += length + rng.randint(1, 2)
        aisles = [(r, c) for r in (1, 4, 7) for c in range(4, WIDTH - 2) if grid[r][c] == "."]
        for r, c in rng.sample(aisles, 6):
            grid[r][c] = "#"
        faces = [
            (r, c)
            for r in (1, 4, 7)
            for c in range(6, WIDTH - 1)
            if grid[r][c] == "." and (grid[r - 1][c] == "#" or grid[r + 1][c] == "#")
        ]
        shelves = tuple(rng.sample(faces, 3))
        dock = (HEIGHT - 2, 1)
        if all(reachable(grid, dock, shelf) for shelf in shelves):
            break
    for r, c in shelves:
        grid[r][c] = "P"
    grid[dock[0]][dock[1]] = "D"
    return Warehouse(tuple("".join(row) for row in grid), dock, shelves)


def reachable(grid: list[list[str]], start: Cell, goal: Cell) -> bool:
    seen = {start}
    stack = [start]
    while stack:
        r, c = stack.pop()
        if (r, c) == goal:
            return True
        for dr, dc in STEPS:
            nxt = (r + dr, c + dc)
            if grid[nxt[0]][nxt[1]] != "#" and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return False


def segments(path: list[Cell]) -> list[tuple[str, int, Cell]]:
    """道を、まっすぐな区間 (向き, 長さ [m], 区間の終わりのマス) に分ける。"""
    out: list[tuple[str, int, Cell]] = []
    for a, b in zip(path, path[1:], strict=False):
        heading = STEPS[(b[0] - a[0], b[1] - a[1])]
        if out and out[-1][0] == heading:
            out[-1] = (heading, out[-1][1] + 1, b)
        else:
            out.append((heading, 1, b))
    return out


def drive(length: int, make_filter, gains: dict, rng: random.Random, bias: float) -> dict:
    """1 つの区間を走って止まる。本当の位置 x と、ロボットの見積もりを、両方記録する。"""
    smoother = make_filter()
    kp, ki, kd = (float(gains[key]) for key in ("kp", "ki", "kd"))
    x = v = integral = 0.0
    previous = None
    still = 0.0
    t = 0.0
    while t < SEGMENT_LIMIT:
        remaining = length - x
        reading = remaining + bias + rng.gauss(0, NOISE)
        speed = -v + rng.gauss(0, SPEED_NOISE)
        estimate = smoother.update(reading, speed)
        if not isinstance(estimate, int | float) or not math.isfinite(estimate):
            raise ValueError(f"Filter.update が数でない値 {estimate!r} を返しました")
        integral += estimate * DT
        change = 0.0 if previous is None else (estimate - previous) / DT
        previous = estimate
        force = min(max(kp * estimate + ki * integral + kd * change, -MAX_FORCE), MAX_FORCE)
        v += (force - DRAG * v) / MASS * DT
        x += v * DT
        t += DT
        if x > length + OVERSHOOT:
            raise Crash(
                f"止まる所を {x - length:.2f} m 通り過ぎて、棚にぶつかりました。"
                "ブレーキが足りません（03 の PID のゲイン）"
            )
        still = still + DT if abs(estimate) < 0.05 and abs(speed) < 0.1 else 0.0
        if still >= SETTLE:
            off = x - length
            if abs(off) > STOP_ERROR:
                where = "手前" if off < 0 else "先"
                raise Crash(
                    f"止まる所より {abs(off):.2f} m {where}で止まり、"
                    "曲がるときに棚の角にぶつかりました。"
                    f"ロボットの見積もりは、残り {estimate:+.2f} m でした"
                    "（02 のフィルターと校正）"
                )
            return {"time": t, "off": off}
    raise Crash(
        f"{SEGMENT_LIMIT:g} 秒たっても止まれませんでした。"
        "見積もりがふらついていないか（02）、ゲインが弱すぎないか（03）を見直しましょう"
    )


def render(house: Warehouse, path: list[Cell], robot: Cell) -> list[str]:
    grid = [list(row) for row in house.grid]
    for r, c in path:
        if grid[r][c] == ".":
            grid[r][c] = "*"
    grid[robot[0]][robot[1]] = "R"
    return ["".join(row) for row in grid]


def deliver(house: Warehouse, robot_parts, bias: float, seed: int, quiet: bool) -> float:
    """3 つの荷物を運ぶ。かかった時間を返す。止まったら Crash を出す。"""
    make_filter, gains, plan = robot_parts
    rng = random.Random(seed * 31 + 7)
    clock = 0.0
    here = house.dock
    legs = []
    for number, shelf in enumerate(house.shelves, start=1):
        legs += [
            (f"荷物 {number} を取りに行く", shelf),
            (f"荷物 {number} を出荷口へ運ぶ", house.dock),
        ]
    for title, target in legs:
        result = plan(list(house.grid), here, target)
        path = [tuple(cell) for cell in result[0]] if isinstance(result, tuple) else []
        trouble = path_problem(Floor(house.grid, here, target), path)
        if trouble:
            raise Crash(f"{title}: 経路がおかしいです。{trouble}（04 の経路計画）")
        parts = segments(path)
        if not quiet:
            print(f"\n{title}（{len(path) - 1} マス・曲がり角 {len(parts) - 1}）")
            print("\n".join("  " + line for line in render(house, path, here)))
        for heading, length, end in parts:
            try:
                run = drive(length, make_filter, gains, rng, bias)
            except Crash as crash:
                raise Crash(f"{title}: {heading}へ {length} m の区間で、{crash}") from None
            clock += run["time"]
            here = end
            if not quiet:
                off, spent = run["off"], run["time"]
                done = f"ずれ {off:+.2f} m・{spent:.1f} 秒"
                print(f"  {heading}へ {length} m 進んで止まった（{done}）")
    return clock


def grade(parts, seeds: list[int], bias: float) -> int:
    passed = 0
    for number, seed in enumerate(seeds, start=1):
        head = f"倉庫 {number}（--seed {seed}）"
        try:
            total = deliver(generate(seed), parts, bias, seed, quiet=True)
        except Crash as crash:
            print(f"💥 {head}: {crash}")
            continue
        passed += 1
        print(f"🎉 {head}: 3 つの荷物を運び切りました（{total:.1f} 秒）")
    print(f"\n{passed}/{len(seeds)} 個の倉庫で、運び切りました")
    return 0 if passed == len(seeds) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="倉庫ロボットのシミュレーター")
    parser.add_argument("robot", help="Filter・GAINS・plan を書いた Python のファイル")
    parser.add_argument("--seed", type=int, default=1, help="倉庫の形と、ノイズを決める種")
    parser.add_argument("--bias", type=float, default=0.25, help="距離センサーのかたより [m]")
    parser.add_argument("--grade", help="採点に使う倉庫の種（カンマ区切り）")
    args = parser.parse_args(argv)
    parts = kit.load(args.robot, "Filter", "GAINS", "plan")
    with kit.blame(args.robot):
        if args.grade:
            return grade(parts, [int(seed) for seed in args.grade.split(",")], args.bias)
        house = generate(args.seed)
        print("倉庫の地図（D 出荷口・P 荷物の棚・# 棚と壁）")
        print("\n".join("  " + line for line in house.grid))
        try:
            total = deliver(house, parts, args.bias, args.seed, quiet=False)
        except Crash as crash:
            print(f"\n💥 {crash}")
            return 0
        print(f"\n🎉 3 つの荷物を運び切りました（{total:.1f} 秒）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

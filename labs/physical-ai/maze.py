"""文字で描いた迷路を、ロボットが歩くシミュレーター（レッスン 01）。

使い方:
  python3 maze.py <頭脳.py> [--seed N] [--log] [--steps N] [--speed 秒]
  python3 maze.py <頭脳.py> --grade N,N,...   いくつもの迷路で採点する

頭脳のファイルには decide(sensors) を書く。sensors は {"front": 2, "left": 0, "right": 1}
のような辞書で、前・左・右の壁までの空きマスの数。返す値は、次に動く向き。
"""

from __future__ import annotations

import argparse
import random
import sys
import time
from dataclasses import dataclass, field

import kit

WALL = "#"
# 北・東・南・西。向きの番号に 1 を足すと、右を向いたことになる
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
ARROWS = "^>v<"
TURNS = {"forward": 0, "right": 1, "back": 2, "left": 3}
OUTCOMES = {
    "goal": "🎉 出口に着きました",
    "crash": "💥 壁にぶつかりました",
    "battery": "🪫 電池が切れました",
    "paused": "⏸ ここで止めました",
    "invalid": "❓ 分からない動きを返しました",
}

Cell = tuple[int, int]


@dataclass(frozen=True)
class Maze:
    rows: tuple[str, ...]
    start: Cell
    goal: Cell
    heading: int

    def free(self, cell: Cell) -> bool:
        return self.rows[cell[0]][cell[1]] != WALL

    @property
    def battery(self) -> int:
        """右手を壁に付けて歩けば、どの道も 2 回までしか通らないので、その歩数を電池にする。"""
        return 2 * sum(row.count(" ") for row in self.rows)


@dataclass
class Robot:
    cell: Cell
    heading: int
    trail: list[Cell] = field(default_factory=list)


@dataclass(frozen=True)
class Result:
    outcome: str
    steps: int
    action: object = None
    bump: Cell | None = None


def generate(seed: int, width: int = 12, height: int = 6) -> Maze:
    """行き止まりはあるが、ぐるりと回る道は無い迷路を、穴を掘るように作る。"""
    rng = random.Random(seed)
    grid = [[WALL] * (2 * width + 1) for _ in range(2 * height + 1)]
    grid[1][1] = " "
    seen = {(0, 0)}
    stack = [(0, 0)]
    while stack:
        y, x = stack[-1]
        options = [
            (y + dy, x + dx)
            for dy, dx in DIRECTIONS
            if 0 <= y + dy < height and 0 <= x + dx < width and (y + dy, x + dx) not in seen
        ]
        if not options:
            stack.pop()
            continue
        ny, nx = rng.choice(options)
        grid[y + ny + 1][x + nx + 1] = " "
        grid[2 * ny + 1][2 * nx + 1] = " "
        seen.add((ny, nx))
        stack.append((ny, nx))
    rows = tuple("".join(row) for row in grid)
    heading = next(h for h, (dr, dc) in enumerate(DIRECTIONS) if rows[1 + dr][1 + dc] != WALL)
    return Maze(rows, (1, 1), (2 * height - 1, 2 * width - 1), heading)


def sense(maze: Maze, robot: Robot) -> dict[str, int]:
    """前・左・右に光を出して、壁までに空いているマスの数を数える。"""

    def distance(direction: int) -> int:
        dr, dc = DIRECTIONS[direction % 4]
        r, c = robot.cell
        count = 0
        while maze.free((r + dr, c + dc)):
            r, c = r + dr, c + dc
            count += 1
        return count

    return {
        "front": distance(robot.heading),
        "left": distance(robot.heading + 3),
        "right": distance(robot.heading + 1),
    }


def run(maze: Maze, decide, limit: int | None = None, watch=None) -> Result:
    """感じる → 考える → 動く を、出口に着くか、ぶつかるか、電池が切れるまでくり返す。"""
    robot = Robot(maze.start, maze.heading, [maze.start])
    battery = min(limit, maze.battery) if limit else maze.battery
    for step in range(1, battery + 1):
        sensors = sense(maze, robot)
        action = decide(dict(sensors))
        if action not in TURNS:
            return Result("invalid", step, action)
        robot.heading = (robot.heading + TURNS[action]) % 4
        dr, dc = DIRECTIONS[robot.heading]
        ahead = (robot.cell[0] + dr, robot.cell[1] + dc)
        if not maze.free(ahead):
            if watch:
                watch(step, sensors, action, robot)
            return Result("crash", step, action, ahead)
        robot.cell = ahead
        robot.trail.append(ahead)
        if watch:
            watch(step, sensors, action, robot)
        if ahead == maze.goal:
            return Result("goal", step, action)
    return Result("paused" if battery < maze.battery else "battery", battery)


def render(maze: Maze, robot: Robot, bump: Cell | None = None) -> list[str]:
    grid = [list(row) for row in maze.rows]
    for r, c in robot.trail:
        grid[r][c] = "."
    for (r, c), mark in ((maze.start, "S"), (maze.goal, "G")):
        grid[r][c] = mark
    if bump:
        grid[bump[0]][bump[1]] = "X"
    r, c = robot.cell
    grid[r][c] = ARROWS[robot.heading]
    return ["".join(row) for row in grid]


def status(step: int, sensors: dict[str, int], action) -> str:
    seen = f"前 {sensors['front']}  左 {sensors['left']}  右 {sensors['right']}"
    return f"{step:3} 歩目　センサー: {seen}　→ {action}"


def result_line(result: Result, maze: Maze) -> str:
    line = f"{OUTCOMES[result.outcome]}（{result.steps} 歩。電池は {maze.battery} 歩分）"
    if result.outcome == "invalid":
        line += f"\n   返した値: {result.action!r}。forward・left・right・back のどれかを返します"
    return line


def show(maze: Maze, decide, args) -> None:
    animate = sys.stdout.isatty() and args.speed > 0 and not args.log
    last: dict = {}

    def watch(step, sensors, action, robot):
        last.update(step=step, sensors=sensors, action=action, robot=robot)
        if args.log:
            print(status(step, sensors, action))
        if animate:
            frame = render(maze, robot) + [status(step, sensors, action)]
            print(f"\033[{len(frame)}A\r" + "\033[K\n".join(frame) + "\033[K")
            time.sleep(args.speed)

    robot = Robot(maze.start, maze.heading, [maze.start])
    if animate:
        print("\n".join(render(maze, robot)) + "\n")
    result = run(maze, decide, args.steps, watch)
    if animate:
        print(f"\033[{len(maze.rows) + 1}A\r", end="")
    elif args.log:
        print()
    print("\n".join(render(maze, last.get("robot", robot), result.bump)))
    if last:
        print(status(last["step"], last["sensors"], last["action"]) + ("\033[K" if animate else ""))
    print(result_line(result, maze))


def grade(decide, seeds: list[int]) -> int:
    passed = 0
    for number, seed in enumerate(seeds, start=1):
        maze = generate(seed)
        result = run(maze, decide)
        passed += result.outcome == "goal"
        mark = "✅" if result.outcome == "goal" else "❌"
        print(f"{mark} 迷路 {number}（--seed {seed}）: {result_line(result, maze)}")
    print(f"\n{passed}/{len(seeds)} 個の迷路で、出口に着きました")
    return 0 if passed == len(seeds) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="迷路を歩くロボットのシミュレーター")
    parser.add_argument("brain", help="decide(sensors) を書いた Python のファイル")
    parser.add_argument("--seed", type=int, default=1, help="迷路の形を決める数（乱数の種）")
    parser.add_argument("--log", action="store_true", help="1 歩ごとのセンサーと動きを出す")
    parser.add_argument("--steps", type=int, help="この歩数で止める")
    parser.add_argument("--speed", type=float, default=0.04, help="1 歩を見せる秒数")
    parser.add_argument("--grade", help="採点に使う迷路の種（カンマ区切り）")
    args = parser.parse_args(argv)
    (decide,) = kit.load(args.brain, "decide")
    with kit.blame(args.brain):
        if args.grade:
            return grade(decide, [int(seed) for seed in args.grade.split(",")])
        show(generate(args.seed), decide, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""床がすべる倉庫で、ロボットが Q 学習でゴールへの行き方を学ぶ（レッスン 05）。

使い方:
  python3 gridworld.py <報酬.py> [--world lesson|holes] [--seed N]
  python3 gridworld.py <報酬.py> --grade N,N,...   穴のある倉庫いくつかで採点する

報酬のファイルには reward(event) を書く。event は、1 歩ごとに起きたことで、
"move"（進んだ）・"wall"（壁や外に当たって進めなかった）・"hole"（穴に落ちた）・
"goal"（ゴールに着いた）のどれか。返した数が、その 1 歩のほうびになる。
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from collections import Counter
from dataclasses import dataclass

import kit

ARROWS = "^v<>"
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]
SIDEWAYS = {0: (2, 3), 1: (2, 3), 2: (0, 1), 3: (0, 1)}
SLIP = 0.1
ALPHA, GAMMA, EPSILON = 0.2, 0.95, 0.1
EPISODES = 3000
MAX_STEPS = 100
TRIALS = 200
SUCCESS_GOAL = 0.9
LESSON_WORLD = (
    "S.........",
    "..##......",
    "..##..##..",
    "......##..",
    ".........G",
)

Cell = tuple[int, int]


@dataclass(frozen=True)
class World:
    rows: tuple[str, ...]

    def find(self, mark: str) -> Cell:
        return next(
            (r, c) for r, row in enumerate(self.rows) for c, ch in enumerate(row) if ch == mark
        )

    def step(self, cell: Cell, action: int, rng: random.Random) -> tuple[Cell, str]:
        """床がすべると、横へ進んでしまう。"""
        if rng.random() < SLIP:
            action = rng.choice(SIDEWAYS[action])
        r, c = cell[0] + MOVES[action][0], cell[1] + MOVES[action][1]
        if not (0 <= r < len(self.rows) and 0 <= c < len(self.rows[0])) or self.rows[r][c] == "#":
            return cell, "wall"
        mark = self.rows[r][c]
        return (r, c), {"X": "hole", "G": "goal"}.get(mark, "move")


def hole_world(seed: int) -> World:
    """下の列が崖になった倉庫。真ん中の段には穴が散らばり、上の 2 段は空いている。"""
    rng = random.Random(seed)
    height, width = 6, 10
    grid = [["."] * width for _ in range(height)]
    for c in range(2, width - 2):
        grid[height - 1][c] = "X"
    for c in rng.sample(range(2, width - 2), rng.randint(2, 4)):
        grid[rng.randint(2, height - 3)][c] = "X"
    grid[height - 1][0] = "S"
    grid[height - 1][width - 1] = "G"
    return World(tuple("".join(row) for row in grid))


def learn(world: World, reward, seed: int) -> dict[Cell, list[float]]:
    """Q 学習。試して、もらったほうびから、マスごとの向きの値 Q を少しずつ直す。"""
    rng = random.Random(seed)
    q: dict[Cell, list[float]] = {}
    start = world.find("S")
    # 半分は、倉庫のいろいろな場所から練習を始める。行ったことの無いマスを減らすため
    floor = [(r, c) for r, row in enumerate(world.rows) for c, ch in enumerate(row) if ch in ".S"]
    for _ in range(EPISODES):
        cell = start if rng.random() < 0.5 else rng.choice(floor)
        for _ in range(MAX_STEPS):
            values = q.setdefault(cell, [0.0] * 4)
            action = rng.randrange(4) if rng.random() < EPSILON else best(values, rng)
            nxt, event = world.step(cell, action, rng)
            value = reward(event)
            if not isinstance(value, int | float) or not math.isfinite(value):
                raise ValueError(f"reward が数でない値 {value!r} を返しました")
            done = event in ("goal", "hole")
            future = 0.0 if done else GAMMA * max(q.setdefault(nxt, [0.0] * 4))
            values[action] += ALPHA * (value + future - values[action])
            cell = nxt
            if done:
                break
    return q


def best(values: list[float], rng: random.Random | None = None) -> int:
    top = max(values)
    choices = [i for i, v in enumerate(values) if v == top]
    return rng.choice(choices) if rng else choices[0]


def evaluate(world: World, q: dict[Cell, list[float]], seed: int) -> Counter:
    """学んだとおりに 200 回動かして、どう終わったかを数える。床は同じようにすべる。"""
    rng = random.Random(seed + 1)
    outcomes: Counter = Counter()
    start = world.find("S")
    for _ in range(TRIALS):
        cell, event = start, "timeout"
        for _ in range(MAX_STEPS):
            cell, event = world.step(cell, best(q.get(cell, [0.0] * 4)), rng)
            if event in ("goal", "hole"):
                break
        outcomes[event if event in ("goal", "hole") else "timeout"] += 1
    return outcomes


def policy_map(world: World, q: dict[Cell, list[float]]) -> list[str]:
    lines = []
    for r, row in enumerate(world.rows):
        marks = []
        for c, ch in enumerate(row):
            if ch in "#XG":
                marks.append(ch)
            elif (r, c) in q and any(q[(r, c)]):
                marks.append(ARROWS[best(q[(r, c)])])
            else:
                marks.append(ch)
        lines.append(" ".join(marks))
    return lines


def summary(outcomes: Counter) -> str:
    return (
        f"ゴール {outcomes['goal']} 回・穴に落ちた {outcomes['hole']} 回・"
        f"時間切れ {outcomes['timeout']} 回（{TRIALS} 回のうち）"
    )


def show(world: World, reward, seed: int) -> None:
    q = learn(world, reward, seed)
    outcomes = evaluate(world, q, seed)
    print(f"{EPISODES} 回の練習で学んだ動き（矢印は、そのマスでいちばんよいと学んだ向き）")
    print("\n".join("  " + line for line in policy_map(world, q)))
    print("# 壁　X 穴　G ゴール")
    print(summary(outcomes))
    print(f"成功率 {outcomes['goal'] / TRIALS:.0%}")


def grade(reward, seeds: list[int]) -> int:
    passed = 0
    for number, seed in enumerate(seeds, start=1):
        world = hole_world(seed)
        outcomes = evaluate(world, learn(world, reward, seed), seed)
        rate = outcomes["goal"] / TRIALS
        ok = rate >= SUCCESS_GOAL
        passed += ok
        mark = "✅" if ok else "❌"
        print(f"{mark} 倉庫 {number}（--seed {seed}）: 成功率 {rate:.0%}。{summary(outcomes)}")
    print(f"\n{passed}/{len(seeds)} 個の倉庫で、成功率 {SUCCESS_GOAL:.0%} 以上でした")
    return 0 if passed == len(seeds) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="床がすべる倉庫で、Q 学習を試す")
    parser.add_argument("reward", help="reward(event) を書いた Python のファイル")
    parser.add_argument("--world", choices=["lesson", "holes"], default="lesson", help="倉庫")
    parser.add_argument("--seed", type=int, default=1, help="穴の場所と、学習の乱数を決める種")
    parser.add_argument("--grade", help="採点に使う倉庫の種（カンマ区切り）")
    args = parser.parse_args(argv)
    (reward,) = kit.load(args.reward, "reward")
    with kit.blame(args.reward):
        if args.grade:
            return grade(reward, [int(seed) for seed in args.grade.split(",")])
        world = World(LESSON_WORLD) if args.world == "lesson" else hole_world(args.seed)
        show(world, reward, args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())

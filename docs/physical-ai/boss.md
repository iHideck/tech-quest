# ボス戦：倉庫ロボットを完成させよ

新しい倉庫で、荷物を運ぶロボットを動かす日が来ました。ところが、前の担当者が残したプログラム `robot.py` で走らせると、ロボットは棚にぶつかって止まってしまいます。ログを読んで原因を突き止め、`robot.py` を直して、3 つの荷物をすべて運び切りましょう。

## 何が起きているか

![図: 倉庫の地図から plan（04 の経路計画）で道を探し、曲がり角ごとの区間に分ける。区間ごとに、距離センサーで止まる所までの残りを測り、Filter（02）で見積もり、GAINS の PID（03）でモーターの力を決める。動くと残りの距離が変わるので、また測る](images/warehouse-robot.svg)

ロボットは、出荷口（`D`）から棚の前（`P`）へ荷物を取りに行き、出荷口へ運びます。これを 3 回くり返します。シミュレーター `warehouse.py` は、`robot.py` の 3 つの部品を使って、ロボットを動かします。

| 部品 | すること | 習ったレッスン |
|---|---|---|
| `plan(grid, start, goal)` | 棚を通らない最短の道を探す | [04 経路計画](04-path-planning.md) |
| `Filter` | 止まる所までの距離を、センサーの値から見積もる | [02 センサーとノイズ](02-sensors.md) |
| `GAINS` | PID のゲイン。見積もった残りの距離を 0 にするように、モーターの力を決める | [03 PID 制御](03-pid.md) |

ロボットは、道を曲がり角ごとの区間に分け、区間の終わりでぴたりと止まってから曲がります。倉庫の通路は狭いので、次のどれかが起きると、棚にぶつかります。

- 止まる所を 0.4 m より多く通り過ぎる
- 止まる所から 0.15 m より多くずれた所で止まり、そこで曲がる
- 道が、棚や荷物の山（`#`）を通る

止まる所までの距離は、02 と同じく、1 秒に 10 回測ります。このロボットの距離センサーには、かたよりがあり、その大きさは分かっていません。

## ミッション：倉庫ロボットを完成させよ

```bash
lab start physical-ai-boss
cd ~/missions/physical-ai-boss
ls
```

`ls` で、`calib.csv` と `robot.py` の 2 つが見えます。`robot.py` が前の担当者のプログラム、`calib.csv` が、このロボットの距離センサーで、壁からちょうど 1.000 m の所を 500 回測った値です。まず、今の `robot.py` で走らせてみましょう。

```bash
python3 /labs/physical-ai/warehouse.py robot.py
```

```text
倉庫の地図（D 出荷口・P 荷物の棚・# 棚と壁）
  ########################
  #...##.............P...#
  #..####..####..######..#
  #..####..####..######..#
  #............P......#..#
  #....#######.####..##..#
  #....#######.####..##..#
  #........#.........P##.#
  #...####..######.####..#
  #D..####..######.####..#
  ########################

荷物 1 を取りに行く（17 マス・曲がり角 1）
  ########################
  #...##.............P...#
  #..####..####..######..#
  #..####..####..######..#
  #************P......#..#
  #*...#######.####..##..#
  #*...#######.####..##..#
  #*.......#.........P##.#
  #*..####..######.####..#
  #R..####..######.####..#
  ########################

💥 荷物 1 を取りに行く: 北へ 5 m の区間で、止まる所を 0.58 m 通り過ぎて、棚にぶつかりました。ブレーキが足りません（03 の PID のゲイン）
```

`R` がロボット、`*` が `plan` の見つけた道です。最初の区間で、止まる所を通り過ぎて棚にぶつかりました。💥 の行の最後に、怪しい部品を習ったレッスンが書いてあります。

`warehouse.py` は、`--seed` で倉庫の形を、`--bias` でセンサーのかたよりを変えられます。`--bias` を付けないと、かたより 0.25 m のセンサーで走ります。採点では、毎回ちがう 2 つの倉庫と、このロボットのセンサーを使います。`calib.csv` から求めたかたよりを `--bias` に付けて試し、直せたと思ったら採点します。

<!-- doctest: fails -->
```bash
lab check physical-ai-boss
```

<details markdown="1">
<summary>ヒント</summary>

`lab hint physical-ai-boss` を打つと、ヒントが 1 つずつ出ます。💥 の行は、次のように読みます。

| 💥 の行の言葉 | 起きたこと | 見直す部品 |
|---|---|---|
| 通り過ぎて | ブレーキが足りない | `GAINS`（03）。D を足す |
| 手前で止まり・先で止まり | 見積もりが、かたよりの分ずれている | `Filter`（02）。校正したかたよりを引く |
| 止まれませんでした | 見積もりがノイズでふらつき、止まったと分からない | `Filter`（02）。ノイズをならす |
| 経路がおかしい | 道が棚を通っている | `plan`（04）。`#` のマスを飛ばす |

1 つ直すと、次のまちがいが見えるようになります。ぶつかる場所が先へ進めば、直した部品は合っています。

</details>

<details markdown="1">
<summary>答えの例</summary>

3 つの部品を、それぞれのミッションで作ったものに入れかえます。

- `GAINS` は、D を足して、ブレーキをかけます。この倉庫ロボットには、ドローンの重力のように押し続ける力が無いので、I は 0 のままでかまいません
- `Filter` は、02 のミッションのカルマンフィルターです。かたより `BIAS` とばらつき `R` は、`calib.csv` から計算します
- `plan` は、地図の外かどうかではなく、`#` のマスかどうかを調べて飛ばします

```bash
cd ~/missions/physical-ai-boss
cat > robot.py <<'EOF'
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
EOF
lab check physical-ai-boss
```

</details>

## コースをふり返る

このボス戦では、コースで覚えたことを全部使いました。

| レッスン | ボス戦で使ったこと |
|---|---|
| [01 フィジカルAIとは](01-sense-think-act.md) | 感じる・考える・動く の輪を、1 秒に 10 回まわす |
| [02 センサーとノイズ](02-sensors.md) | 校正でかたよりを引き、カルマンフィルターでノイズをならす |
| [03 PID 制御](03-pid.md) | D のブレーキで、行き過ぎずにぴたりと止まる |
| [04 経路計画](04-path-planning.md) | A* で、棚を通らない最短の道を探す |
| [05 学習するロボット](05-robot-learning.md) | ルールの代わりに、試して学ぶやり方もある |

[コースの入口へ戻る →](README.md)

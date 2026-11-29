"""ai-02 の準備と採点。

python3 grade.py make <作業場所> <答えの置き場>   新しい記録を作る（大きさの幅が毎回変わる）
python3 grade.py check <作業場所> <答えの置き場>  config.toml の設定で学習し、誤差が目標以下かを見る
"""

from __future__ import annotations

import math
import random
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import MAX_STEPS, descend, goal, load, mse  # noqa: E402


def make(path: Path) -> None:
    rng = random.Random()
    biggest = math.exp(rng.uniform(math.log(0.5), math.log(20)))
    seconds_per_gb = rng.uniform(2, 20)
    lines = ["大きさ,時間"]
    for _ in range(30):
        x = float(f"{rng.uniform(0.1 * biggest, biggest):.3g}")
        y = seconds_per_gb * x + rng.gauss(0, 0.05 * seconds_per_gb * biggest)
        lines.append(f"{x:g},{y:.4g}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_config(path: Path) -> tuple[float, int]:
    try:
        with open(path, "rb") as f:
            config = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ValueError(f"config.toml が読めません（{error}）") from None
    lr, steps = config.get("learning_rate"), config.get("steps")
    if isinstance(lr, bool) or not isinstance(lr, int | float) or not 0 < lr < math.inf:
        raise ValueError("learning_rate は 0 より大きい数にしてください（例: 0.01）")
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_STEPS:
        raise ValueError(f"steps は 1〜{MAX_STEPS} の整数にしてください（{MAX_STEPS} 回まで）")
    return float(lr), steps


def check(work: Path, secret: Path) -> int:
    try:
        lr, steps = read_config(work / "config.toml")
    except ValueError as error:
        print(f"❌ {error}")
        return 1
    xs, ys = load(secret / "data.csv")
    error, target = descend(xs, ys, lr, steps), goal(xs, ys)
    result = f"学習率 {lr:g}・{steps} 回で学習すると、誤差は {error:.4g}（目標 {target:.4g} 以下）"
    if error <= target:
        print(f"✅ {result}")
        return 0
    if math.isinf(error) or error > mse(0.0, xs, ys):
        reason = "誤差がどんどん大きくなりました（発散）。学習率を小さくしましょう"
    elif 2 * lr * sum(x * x for x in xs) / len(xs) > 1:
        reason = "行き過ぎて、谷の両側を行ったり来たりしています。学習率を少し小さくしましょう"
    else:
        reason = "歩幅が小さく、谷の底に着いていません。学習率を大きくしましょう"
    print(f"❌ {result}。{reason}")
    return 1


if __name__ == "__main__":
    mode, work, secret = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if mode == "make":
        make(secret / "data.csv")
    else:
        sys.exit(check(work, secret))

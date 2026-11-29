"""ai-04 の採点。学ぶ人の xor.py の train を、毎回ちがう乱数の種で 5 回学習させる。

python3 grade.py <作業場所> <学ぶ人>
5 回とも XOR の 4 問を全部当てれば合格。入力の並びも、回ごとに入れかえる。
"""

from __future__ import annotations

import math
import random
import sys
import tomllib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from grading import ask_learner, serve  # noqa: E402

INPUTS = [[0, 0], [0, 1], [1, 0], [1, 1]]
ANSWERS = [0, 1, 1, 0]
RUNS = 5
LIMITS = {"hidden": 64, "epochs": 10000}


def learner(work: str) -> None:
    sys.path.insert(0, work)
    import xor

    def answer(job):
        outputs = []
        for seed, order in zip(job["seeds"], job["orders"], strict=True):
            X = np.array([INPUTS[i] for i in order], dtype=float)
            y = np.array([[ANSWERS[i]] for i in order], dtype=float)
            params = xor.train(
                X, y, hidden=job["hidden"], lr=job["lr"], epochs=job["epochs"], seed=seed
            )
            outputs.append([float(v) for v in np.ravel(xor.predict(params, X))])
        return outputs

    serve(answer)


def read_config(path: Path) -> dict:
    try:
        with open(path, "rb") as f:
            config = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise ValueError(f"config.toml が読めません（{error}）") from None
    hidden, lr, epochs = config.get("hidden"), config.get("learning_rate"), config.get("epochs")
    for name, value in (("hidden", hidden), ("epochs", epochs)):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= LIMITS[name]:
            raise ValueError(f"{name} は 1〜{LIMITS[name]} の整数にしてください")
    if isinstance(lr, bool) or not isinstance(lr, int | float) or not 0 < lr <= 100:
        raise ValueError("learning_rate は 0 より大きく、100 以下の数にしてください")
    return {"hidden": hidden, "lr": float(lr), "epochs": epochs}


def main(work: Path, user: str) -> int:
    try:
        job = read_config(work / "config.toml")
    except ValueError as error:
        print(f"❌ {error}")
        return 1
    rng = random.Random()
    job["seeds"] = [rng.randrange(1_000_000) for _ in range(RUNS)]
    job["orders"] = [rng.sample(range(4), 4) for _ in range(RUNS)]
    outputs, problem = ask_learner(user, str(work), __file__, job)
    if problem:
        print(f"❌ xor.py の train と predict を動かすと、{problem}")
        return 1
    solved, hits = 0, 0
    for seed, order, out in zip(job["seeds"], job["orders"], outputs, strict=True):
        marks = [
            (not math.isnan(p) and p > 0.5) == (ANSWERS[i] == 1)
            for i, p in zip(order, out, strict=True)
        ]
        hits += sum(marks)
        solved += all(marks)
        print(f"   乱数の種 {seed:6d}: " + " ".join("○" if m else "×" for m in marks))
    result = f"{RUNS} 回の学習のうち、全問正解は {solved} 回"
    if solved == RUNS:
        print(f"✅ {result}")
        return 0
    if job["hidden"] == 1:
        reason = "隠れ層のニューロンが 1 つでは、線を 1 本しか引けず、XOR は分けられません"
    elif hits < RUNS * 4 / 2:
        reason = "当たりが半分にも届きません。python3 xor.py で、誤差が減っているかを確かめましょう"
    elif solved > 0:
        reason = "重みの初めの値しだいで、解けない回があります。ニューロンを増やすと安定します"
    else:
        reason = "学習が足りないようです。学習率・回数・隠れ層の数を見直しましょう"
    print(f"❌ {result}。{reason}")
    return 1


if __name__ == "__main__":
    if sys.argv[1] == "learner":
        learner(sys.argv[2])
    else:
        sys.exit(main(Path(sys.argv[1]), sys.argv[2]))

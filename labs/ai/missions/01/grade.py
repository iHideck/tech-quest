"""ai-01 の採点。初めて見る果物を作り、学ぶ人の fruit.py の predict に当てさせる。

使い方（root で）: python3 grade.py <作業場所> <学ぶ人>
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from grading import ask_learner, serve  # noqa: E402

NAMES = ["みかん", "レモン", "りんご", "キウイ"]
# 果物ごとの、幅と高さ（cm）の真ん中。train.csv も同じ分かれ方から作った
CENTERS = np.array([(6.0, 4.8), (5.4, 7.6), (8.2, 7.6), (4.4, 5.6)])
SPREAD = 0.5
PER_KIND = 500
GOAL = 0.90


def new_fruits(rng: np.random.Generator) -> tuple[list[list[float]], list[str]]:
    kinds = np.repeat(np.arange(len(NAMES)), PER_KIND)
    sizes = np.round(CENTERS[kinds] + rng.normal(0, SPREAD, (len(kinds), 2)), 1)
    order = rng.permutation(len(kinds))
    return sizes[order].tolist(), [NAMES[k] for k in kinds[order]]


def learner(work: str) -> None:
    sys.path.insert(0, work)
    import fruit

    with open(HERE / "train.csv", encoding="utf-8") as f:
        train = [((float(r["幅"]), float(r["高さ"])), r["果物"]) for r in csv.DictReader(f)]
    serve(lambda sizes: [str(fruit.predict(train, tuple(x))) for x in sizes])


def main(work: str, user: str) -> int:
    sizes, names = new_fruits(np.random.default_rng())
    answers, problem = ask_learner(user, work, __file__, sizes)
    if problem:
        print(f"❌ fruit.py の predict が{problem}。python3 fruit.py で確かめてください")
        return 1
    hits = sum(a == n for a, n in zip(answers, names, strict=True))
    rate = hits / len(names)
    result = f"初めて見る果物 {len(names)} 個のうち {hits} 個が当たり（{rate:.1%}）"
    if rate < GOAL:
        print(f"❌ {result}。目標は 90% 以上です")
        return 1
    print(f"✅ {result}")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "learner":
        learner(sys.argv[2])
    else:
        sys.exit(main(sys.argv[1], sys.argv[2]))

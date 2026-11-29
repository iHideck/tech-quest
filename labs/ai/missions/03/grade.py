"""ai-03 の準備と採点。

python3 grade.py make <作業場所> <答えの置き場>
    digits を、学ぶ人に渡す分と、試験に残す分に分ける（分け方は毎回変わる）
python3 grade.py check <作業場所> <答えの置き場> <学ぶ人>
    model.pkl に、残しておいた試験の画像を読ませる
"""

from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from grading import ask_learner, serve  # noqa: E402

GOAL = 0.95


def make(work: Path, secret: Path) -> None:
    from sklearn.datasets import load_digits
    from sklearn.model_selection import train_test_split

    X, y = load_digits(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y)
    np.savez(work / "train.npz", X=X_train, y=y_train)
    np.savez(secret / "test.npz", X=X_test, y=y_test)


def learner(work: str) -> None:
    with open(Path(work) / "model.pkl", "rb") as f:
        model = pickle.load(f)
    serve(lambda images: [int(v) for v in model.predict(np.array(images))])


def check(work: Path, secret: Path, user: str) -> int:
    if not (work / "model.pkl").is_file():
        print("❌ model.pkl がありません。python3 train.py で作りましょう")
        return 1
    test = np.load(secret / "test.npz")
    answers, problem = ask_learner(user, str(work), __file__, test["X"].tolist())
    if problem:
        print(f"❌ model.pkl に数字を読ませると、{problem}")
        return 1
    answers, truth = np.array(answers), test["y"]
    print("   数字  " + "  ".join(f"{d:>4d}" for d in range(10)))
    recalls = [((answers == d) & (truth == d)).sum() / (truth == d).sum() for d in range(10)]
    print(" 再現率  " + "  ".join(f"{r:4.2f}" for r in recalls))
    hits, rate = int((answers == truth).sum()), float((answers == truth).mean())
    result = f"残しておいた {len(truth)} 枚のうち {hits} 枚が当たり（正解率 {rate:.1%}）"
    if rate < GOAL:
        print(f"❌ {result}。目標は 95% 以上です")
        return 1
    print(f"✅ {result}")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "learner":
        learner(sys.argv[2])
    elif sys.argv[1] == "make":
        make(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        sys.exit(check(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]))

"""ai-boss の準備と採点。

python3 grade.py make <作業場所> <答えの置き場>
    作り物のメッセージで、学習用の train.csv・試しに読む inbox.txt・試験用の 400 通を作る
python3 grade.py check <作業場所> <答えの置き場> <学ぶ人>
    試験用の 400 通（新しい手口が 3 割）を filter.py に流し込み、F1 を測る
"""

from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
sys.path.insert(0, str(HERE.parents[1] / "spam"))
from grading import run_learner  # noqa: E402
from messages import make as make_messages  # noqa: E402

GOAL = 0.90


def write_csv(path: Path, rows) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["迷惑", "本文"])
        writer.writerows(rows)


def make(work: Path, secret: Path) -> None:
    rng = random.Random()
    write_csv(work / "train.csv", make_messages(rng, 600))
    inbox = make_messages(rng, 8, spam_rate=0.5, new_rate=0.5)
    (work / "inbox.txt").write_text("".join(text + "\n" for _, text in inbox), encoding="utf-8")
    write_csv(secret / "test.csv", make_messages(rng, 400, new_rate=0.3))


def check(work: Path, secret: Path, user: str) -> int:
    if not (work / "filter.py").is_file():
        print("❌ filter.py がありません。迷惑なら 1、ふつうなら 0 を出すフィルターを作りましょう")
        return 1
    with open(secret / "test.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    truth = [int(r["迷惑"]) for r in rows]
    stdin = "".join(r["本文"] + "\n" for r in rows)
    out, problem = run_learner(user, str(work), ["filter.py"], stdin, timeout=120)
    if problem:
        print(f"❌ filter.py にメッセージを流し込むと、{problem}")
        return 1
    lines = out.split()
    if len(lines) != len(truth) or any(line not in ("0", "1") for line in lines):
        print(f"❌ {len(truth)} 通を流し込んだのに、filter.py の出力は {len(lines)} 行でした。")
        print("   1 通につき 1 行、迷惑なら 1、ふつうなら 0 だけを出してください")
        return 1
    said = [int(line) for line in lines]
    hit = sum(1 for s, t in zip(said, truth, strict=True) if s == 1 and t == 1)
    precision = hit / max(1, sum(said))
    recall = hit / max(1, sum(truth))
    f1 = 2 * precision * recall / (precision + recall) if hit else 0.0
    print(f"   迷惑と判定した {sum(said)} 通のうち、本当に迷惑: {hit} 通（適合率 {precision:.3f}）")
    print(f"   本当に迷惑な {sum(truth)} 通のうち、見つけた: {hit} 通（再現率 {recall:.3f}）")
    if f1 < GOAL:
        print(f"❌ F1 は {f1:.3f}。目標は {GOAL:.2f} 以上です")
        return 1
    print(f"✅ F1 は {f1:.3f}。迷惑メッセージを見分けました")
    return 0


if __name__ == "__main__":
    mode, work, secret = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if mode == "make":
        make(work, secret)
    else:
        sys.exit(check(work, secret, sys.argv[4]))

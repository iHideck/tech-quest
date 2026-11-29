"""名前の札が取れた果物を、大きさ（幅と高さ）から当てる。"""

import csv
import math


def load(path):
    """CSV を読み、((幅, 高さ), 果物の名前) の並びにする。"""
    with open(path, encoding="utf-8") as f:
        return [((float(r["幅"]), float(r["高さ"])), r["果物"]) for r in csv.DictReader(f)]


def predict(train, x):
    """大きさ x = (幅, 高さ) の果物の名前を、train（覚えた果物）から当てる。"""
    nearest = sorted(train, key=lambda item: math.dist(item[0], x))
    # TODO: 今は、いちばん近い 1 個の名前を、そのまま答えている
    return nearest[0][1]


if __name__ == "__main__":
    train = load("train.csv")
    sample = load("sample.csv")
    hits = sum(predict(train, x) == name for x, name in sample)
    print(f"sample.csv で試すと {hits}/{len(sample)} 個が当たり（目標は 90% 以上）")

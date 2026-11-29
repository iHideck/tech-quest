"""ai-05 の採点。毎回ちがう点数の並びで、学ぶ人の softmax と sample_top_k を確かめる。

python3 grade.py <作業場所> <学ぶ人>
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
from grading import ask_learner, serve  # noqa: E402

DRAWS = 4000
TOLERANCE = 0.035


def reference(logits, temperature):
    z = np.asarray(logits, dtype=float) / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def learner(work: str) -> None:
    sys.path.insert(0, work)
    import sampling

    def answer(job):
        probs = [[float(p) for p in sampling.softmax(c["logits"], c["t"])] for c in job["softmax"]]
        counts = []
        for c in job["sample"]:
            rng = np.random.default_rng(c["seed"])
            picks = [
                int(sampling.sample_top_k(c["logits"], c["k"], c["t"], rng)) for _ in range(DRAWS)
            ]
            counts.append([picks.count(i) for i in range(len(c["logits"]))] + [len(picks)])
        return {"softmax": probs, "sample": counts}

    serve(answer)


def make_job(rng: np.random.Generator) -> dict:
    softmax_cases = [
        {"logits": rng.normal(0, 3, rng.integers(3, 12)).tolist(), "t": float(t)}
        for t in rng.uniform(0.2, 5, 4)
    ]
    big = 1000 + rng.normal(0, 2, 5)
    softmax_cases.append({"logits": big.tolist(), "t": 1.0})
    softmax_cases.append({"logits": (-big).tolist(), "t": 0.5})
    sample_cases = [
        {"logits": rng.normal(0, 2, 8).tolist(), "k": k, "t": t, "seed": int(rng.integers(1 << 30))}
        for k, t in ((1, 1.0), (3, 0.7), (5, 2.0))
    ]
    return {"softmax": softmax_cases, "sample": sample_cases}


def check_softmax(cases, results) -> str | None:
    for i, (case, got) in enumerate(zip(cases, results, strict=True)):
        if len(got) != len(case["logits"]):
            return f"softmax が返した確率の数（{len(got)} 個）が、点数の数とちがいます"
        if not all(math.isfinite(p) for p in got):
            if abs(case["logits"][0]) > 500:
                return (
                    "点数が 1000 くらいの大きな数のとき、softmax の答えが nan や inf になりました"
                )
            return "softmax の答えに nan や inf が混じっています"
        if not np.allclose(got, reference(case["logits"], case["t"]), rtol=1e-6, atol=1e-9):
            if i >= len(cases) - 2:
                return "点数がとても大きい（または小さい）とき、softmax の答えがずれています"
            return f"温度 {case['t']:.2f} の softmax の答えが、正しい確率とちがいます"
    return None


def check_sampling(cases, results) -> str | None:
    for case, counts in zip(cases, results, strict=True):
        *picked, total = counts
        logits = np.asarray(case["logits"])
        top = np.argsort(logits)[::-1][: case["k"]]
        outside = [i for i in range(len(logits)) if i not in top and picked[i] > 0]
        if outside:
            return f"k = {case['k']} なのに、点数が上位 {case['k']} 個に入らない候補を選びました"
        expected = reference(logits[top], case["t"])
        for p, i in zip(expected, top, strict=True):
            if abs(picked[i] / total - p) > TOLERANCE:
                share = f"{picked[i] / total:.3f}"
                return (
                    f"k = {case['k']}・温度 {case['t']} で {total} 回選ぶと、"
                    f"確率 {p:.3f} の候補が {share} の割合で選ばれました"
                )
    return None


def main(work: Path, user: str) -> int:
    job = make_job(np.random.default_rng())
    result, problem = ask_learner(user, str(work), __file__, job)
    if problem:
        print(f"❌ sampling.py の関数を動かすと、{problem}")
        return 1
    problem = check_softmax(job["softmax"], result["softmax"])
    if problem:
        print(f"❌ {problem}")
        return 1
    print("✅ softmax: 温度を変えても、大きな点数でも、正しい確率になりました")
    problem = check_sampling(job["sample"], result["sample"])
    if problem:
        print(f"❌ {problem}")
        return 1
    print(f"✅ sample_top_k: 上位 k 個だけから、確率どおりの割合で選びました（{DRAWS} 回ずつ）")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "learner":
        learner(sys.argv[2])
    else:
        sys.exit(main(Path(sys.argv[1]), sys.argv[2]))

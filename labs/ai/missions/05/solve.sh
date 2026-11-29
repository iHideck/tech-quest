#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cd "$WORK_DIR"
cat >sampling.py <<'EOF'
"""言語モデルが次の文字を選ぶときの、温度付きのソフトマックスと、top-k のサンプリング。"""

import numpy as np


def softmax(logits, temperature=1.0):
    z = np.asarray(logits, dtype=float) / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


def sample_top_k(logits, k, temperature, rng):
    logits = np.asarray(logits, dtype=float)
    top = np.argsort(logits)[::-1][:k]
    p = softmax(logits[top], temperature)
    return int(top[rng.choice(len(top), p=p)])
EOF
python3 generate.py 0.8 5

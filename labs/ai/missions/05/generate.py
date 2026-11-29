"""sampling.py の関数で、「注文の多い料理店」の文字の 3-gram から文を作る。

使い方: python3 generate.py 温度 k   例: python3 generate.py 0.8 5
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sampling import sample_top_k

lines = Path("/labs/ai/text/chumon.txt").read_text(encoding="utf-8").splitlines()
text = "".join(line.strip() for line in lines)
counts = defaultdict(Counter)
for i in range(len(text) - 2):
    counts[text[i : i + 2]][text[i + 2]] += 1

temperature, k = float(sys.argv[1]), int(sys.argv[2])
rng = np.random.default_rng()
out = "二人の紳士は"
for _ in range(80):
    found = counts[out[-2:]]
    if not found:
        break
    chars = list(found)
    out += chars[sample_top_k(np.log(list(found.values())), k, temperature, rng)]
print(out)

"""ミッション iot-02 の工場の配置を、毎回ちがう形で作る。答えは、ライン 2 でいちばん熱い機械。

python3 layout.py 配置.json 答え.txt
"""

from __future__ import annotations

import json
import random
import sys

PREFIX = "lab/iot-02/night"
MACHINES = [
    "oven",
    "dryer",
    "mixer",
    "kiln",
    "boiler",
    "press",
    "washer",
    "sealer",
    "roaster",
    "chiller",
]


def make_layout(rng: random.Random) -> tuple[dict[str, float | str], str]:
    layout: dict[str, float | str] = {}
    line2 = rng.sample(MACHINES, rng.randint(3, 4))
    # 12 度ずつ離した中から選ぶので、値がゆれても、いちばん熱い機械は入れかわらない
    temperatures = rng.sample(range(30, 240, 12), len(line2))
    for name, temperature in zip(line2, temperatures, strict=True):
        layout[f"{PREFIX}/line2/{name}/temperature"] = float(temperature)
        if rng.random() < 0.5:
            layout[f"{PREFIX}/line2/{name}/humidity"] = float(rng.randint(20, 80))
    hottest = max(temperatures)
    # フィルターを広く取りすぎたときにだけ混ざる値は、ライン 2 のどの温度よりも高くする
    layout[f"{PREFIX}/line2/{rng.choice(line2)}/temperature/target"] = float(
        hottest + rng.randint(15, 40)
    )
    layout[f"{PREFIX}/line2/status"] = "running"
    for line, count in (("line1", 2), ("line3", 1)):
        for name in rng.sample(MACHINES, count):
            layout[f"{PREFIX}/{line}/{name}/temperature"] = float(hottest + rng.randint(20, 120))
            layout[f"{PREFIX}/{line}/{name}/vibration"] = round(rng.uniform(0.5, 3.0), 1)
        layout[f"{PREFIX}/{line}/status"] = rng.choice(["running", "stopped"])
    return dict(sorted(layout.items())), line2[temperatures.index(hottest)]


def main(argv: list[str]) -> None:
    layout, answer = make_layout(random.Random())
    with open(argv[0], "w", encoding="utf-8") as file:
        json.dump(layout, file, indent=2)
    with open(argv[1], "w", encoding="utf-8") as file:
        file.write(answer + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])

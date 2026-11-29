"""ミッション iot-02 の採点。

フィルターがライン 2 の温度だけに合うかを、ワイルドカードの意味どおりに確かめる。

python3 judge.py 配置.json 答え.txt filter.txt hottest.txt
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import NoReturn

from paho.mqtt.client import topic_matches_sub


def fail(message: str) -> NoReturn:
    print(f"❌ {message}")
    sys.exit(1)


def ok(message: str) -> None:
    print(f"✅ {message}")


def is_valid_filter(text: str) -> bool:
    levels = text.split("/")
    for index, level in enumerate(levels):
        if "#" in level and (level != "#" or index != len(levels) - 1):
            return False
        if "+" in level and level != "+":
            return False
    return text != ""


def is_line2_temperature(topic: str) -> bool:
    levels = topic.split("/")
    return len(levels) == 6 and levels[3] == "line2" and levels[5] == "temperature"


def main(argv: list[str]) -> None:
    layout = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    answer = Path(argv[1]).read_text(encoding="utf-8").strip()
    filter_file, hottest_file = Path(argv[2]), Path(argv[3])

    if not filter_file.is_file():
        fail("filter.txt がありません。echo 'フィルター' > filter.txt のように書いてください")
    lines = [line.strip() for line in filter_file.read_text(encoding="utf-8").splitlines()]
    lines = [line for line in lines if line]
    if len(lines) != 1:
        fail("filter.txt には、フィルターを 1 行だけ書いてください")
    topic_filter = lines[0]
    if not is_valid_filter(topic_filter):
        fail(
            f"フィルター「{topic_filter}」は書き方がまちがっています。"
            "+ と # は 1 段まるごとに使い、# は最後の段にだけ置きます"
        )
    topics = list(layout)
    wanted = {topic for topic in topics if is_line2_temperature(topic)}
    matched = {topic for topic in topics if topic_matches_sub(topic_filter, topic)}
    if extra := sorted(matched - wanted):
        fail(f"フィルター「{topic_filter}」だと、ライン 2 の温度ではない {extra[0]} まで届きます")
    if missing := sorted(wanted - matched):
        fail(f"フィルター「{topic_filter}」だと、ライン 2 の温度の {missing[0]} が届きません")
    ok(f"フィルター「{topic_filter}」は、ライン 2 の温度 {len(wanted)} 個だけに合います")

    if not hottest_file.is_file():
        fail("hottest.txt がありません。いちばん熱い機械の名前を書いてください")
    hottest = hottest_file.read_text(encoding="utf-8").strip()
    if "/" in hottest:
        fail("hottest.txt には、トピックではなく、機械の名前（5 段目）だけを書いてください")
    if hottest != answer:
        fail(
            f"hottest.txt の「{hottest}」は、ライン 2 でいちばん熱い機械ではありません。"
            "集めた温度を見比べてください"
        )
    ok(f"ライン 2 でいちばん熱いのは {answer} です")


if __name__ == "__main__":
    main(sys.argv[1:])

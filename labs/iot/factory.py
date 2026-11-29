"""練習の工場。機械のセンサーが、1 秒ごとに値を送り続ける。

  python3 /labs/iot/factory.py            練習の配置で動かす（止めるのは Ctrl+C か kill）
  python3 /labs/iot/factory.py 配置.json   ファイルの配置で動かす（ミッション iot-02）

配置は「トピック → 値」の表。数は少しゆらして、文字はそのまま送る。
"""

from __future__ import annotations

import json
import random
import sys
import time

import paho.mqtt.client as mqtt

DEMO = {
    "lab/iot-02/factory/line1/press/temperature": 61.0,
    "lab/iot-02/factory/line1/press/vibration": 1.2,
    "lab/iot-02/factory/line1/status": "running",
    "lab/iot-02/factory/line2/oven/temperature": 182.0,
    "lab/iot-02/factory/line2/oven/humidity": 12.0,
    "lab/iot-02/factory/line2/cooler/temperature": 4.0,
    "lab/iot-02/factory/line2/status": "running",
}


def reading(base: float | str) -> str:
    if isinstance(base, str):
        return base
    return f"{base + random.uniform(-0.3, 0.3):.1f}"


def main(argv: list[str]) -> None:
    layout = DEMO
    if argv:
        with open(argv[0], encoding="utf-8") as file:
            layout = json.load(file)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect("mqtt", 1883)
    client.loop_start()
    root = "/".join(next(iter(layout)).split("/")[:3])
    print(
        f"工場が動き出しました。{root}/… に、1 秒ごとに {len(layout)} 個の値を送ります", flush=True
    )
    try:
        while True:
            for topic, base in layout.items():
                client.publish(topic, reading(base))
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main(sys.argv[1:])

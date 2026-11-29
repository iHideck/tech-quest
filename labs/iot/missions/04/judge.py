"""ミッション iot-04 の採点。試しの値を流して、見張り番の知らせを確かめる。

python3 judge.py しきい値 見張り番のPID 見張り番の出力のファイル
"""

from __future__ import annotations

import json
import queue
import random
import sys
import time
from pathlib import Path
from typing import NoReturn

import paho.mqtt.client as mqtt

SENSORS = "lab/iot-04/sensors"
ALERTS = "lab/iot-04/alerts"


def fail(message: str) -> NoReturn:
    print(f"❌ {message}")
    sys.exit(1)


def ok(message: str) -> None:
    print(f"✅ {message}")


def alive(pid: int) -> bool:
    # 止まったあとも、片付けられるまではゾンビ（Z）として /proc に残る
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except FileNotFoundError:
        return False
    return stat.rsplit(")", 1)[1].split()[0] != "Z"


def make_readings(threshold: float) -> dict[str, float]:
    names = random.sample(range(16**3), 5)
    highs = [round(threshold + random.uniform(0.6, 8.0), 1) for _ in range(2)]
    lows = [round(threshold - random.uniform(0.5, 10.0), 1) for _ in range(3)]
    temperatures = highs + lows
    random.shuffle(temperatures)
    return {f"sensor-{name:03x}": t for name, t in zip(names, temperatures, strict=True)}


def alert_temperature(payload: bytes) -> float | None:
    try:
        data = json.loads(payload)
    except ValueError:
        return None
    if isinstance(data, dict) and isinstance(data.get("temperature"), int | float):
        return float(data["temperature"])
    return None


def main(argv: list[str]) -> None:
    threshold, pid, log = float(argv[0]), int(argv[1]), Path(argv[2])
    inbox: queue.Queue[tuple[str, bytes]] = queue.Queue()

    def stopped() -> NoReturn:
        lines = log.read_text(errors="replace").splitlines()
        last = lines[-1] if lines else "何も出力していません"
        fail(f"guard.py が止まりました（{last}）。python3 guard.py で動かすと、くわしく見られます")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = lambda _client, _userdata, message: inbox.put(
        (message.topic, message.payload)
    )
    client.connect("mqtt", 1883)
    client.loop_start()
    client.subscribe(f"{ALERTS}/#", qos=1)

    # 見張り番が購読を終えるまでの時間はまちまちなので、試しの 1 台に知らせが来るまで送り続ける
    probe = f"probe-{random.randrange(16**4):04x}"
    probe_reading = json.dumps({"temperature": round(threshold + 5, 1), "humidity": 50})
    ready_by = time.monotonic() + 15
    ready = False
    while not ready and time.monotonic() < ready_by:
        if not alive(pid):
            stopped()
        client.publish(f"{SENSORS}/{probe}", probe_reading, qos=1)
        until = time.monotonic() + 1
        while not ready and (left := until - time.monotonic()) > 0:
            try:
                topic, _ = inbox.get(timeout=left)
            except queue.Empty:
                break
            ready = topic == f"{ALERTS}/{probe}"
    if not ready:
        fail(
            f"しきい値 {threshold} を超えた温度を送っても、"
            f"{ALERTS}/<デバイス> に知らせが届きません。"
            f"購読するのは {SENSORS}/+ です"
        )
    ok("見張り番が、しきい値を超えた温度に気づいて知らせました")

    time.sleep(0.5)
    while not inbox.empty():
        inbox.get_nowait()
    readings = make_readings(threshold)
    for device, temperature in readings.items():
        reading = {"temperature": temperature, "humidity": random.randint(30, 70)}
        client.publish(f"{SENSORS}/{device}", json.dumps(reading), qos=1)
    time.sleep(3)
    if not alive(pid):
        stopped()

    alerts: dict[str, list[bytes]] = {}
    while not inbox.empty():
        topic, payload = inbox.get_nowait()
        if topic != f"{ALERTS}/{probe}":
            alerts.setdefault(topic, []).append(payload)
    for topic in alerts:
        device = topic.removeprefix(f"{ALERTS}/")
        if device not in readings:
            fail(f"知らせのトピック {topic} は、{ALERTS}/<デバイスの名前> の形になっていません")
        if len(alerts[topic]) > 3:
            fail(
                f"{topic} への知らせが止まりません。自分の知らせを、また受け取っていませんか。"
                f"購読は {SENSORS}/+ だけにします"
            )
    for device, temperature in readings.items():
        topic = f"{ALERTS}/{device}"
        if temperature <= threshold and topic in alerts:
            fail(
                f"{device} の {temperature} 度は、しきい値 {threshold} 以下なのに、"
                "知らせが届きました"
            )
        if temperature > threshold and topic not in alerts:
            fail(
                f"{device} の {temperature} 度は、しきい値 {threshold} を超えていますが、"
                f"{topic} に知らせが届きません"
            )
        for payload in alerts.get(topic, []):
            got = alert_temperature(payload)
            if got is None or abs(got - temperature) > 1e-6:
                text = payload.decode(errors="replace")
                fail(
                    f"{topic} の中身「{text}」は、"
                    f"temperature に {temperature} を入れた JSON ではありません"
                )
    count = sum(1 for t in readings.values() if t > threshold)
    ok(
        f"5 台のうち、しきい値 {threshold} を超えた {count} 台にだけ、"
        "温度を入れた JSON で知らせました"
    )
    client.disconnect()
    client.loop_stop()


if __name__ == "__main__":
    main(sys.argv[1:])

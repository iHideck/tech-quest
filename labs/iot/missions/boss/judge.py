"""ボス戦の採点。農場に出来事を起こし、そのたびに見張り役のまとめが正しく変わるかを確かめる。

python3 judge.py 状態のフォルダ 見張り役のPID 見張り役の出力のファイル
"""

from __future__ import annotations

import json
import sys
import threading
import time
from pathlib import Path
from typing import NoReturn

import paho.mqtt.client as mqtt
from farm import FARM, read_plan, write_plan

SUMMARY = "lab/iot-boss/summary"
KEYS = ("online", "offline", "thirsty")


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


def expected(plan: dict, watered: set[str]) -> dict[str, set[str]]:
    online = {d["id"] for d in plan["devices"] if d["power"]}
    thirsty = {
        d["id"]
        for d in plan["devices"]
        if d["power"] and d["moisture"] < 30 and d["id"] not in watered
    }
    return {
        "online": online,
        "offline": {d["id"] for d in plan["devices"]} - online,
        "thirsty": thirsty,
    }


def parse(payload: bytes) -> dict[str, set[str]] | str:
    """まとめを読む。読めないときは、その理由を返す。"""
    text = payload.decode(errors="replace")
    try:
        data = json.loads(text)
    except ValueError:
        return f"まとめ「{text[:60]}」が JSON ではありません"
    if not isinstance(data, dict) or not all(isinstance(data.get(k), list) for k in KEYS):
        return f"まとめ「{text[:60]}」に、online・offline・thirsty の 3 つの並びがそろっていません"
    return {key: {str(name) for name in data[key]} for key in KEYS}


def difference(got: dict[str, set[str]], want: dict[str, set[str]]) -> str:
    for key in KEYS:
        if missing := sorted(want[key] - got[key]):
            return f"まとめの {key} に {', '.join(missing)} がありません"
        if extra := sorted(got[key] - want[key]):
            return f"まとめの {key} に {', '.join(extra)} が入っています"
    return ""


class Board:
    """見張り役が出したまとめのうち、いちばん新しいもの。"""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.latest: bytes | None = None

    def on_message(self, client, userdata, message) -> None:
        with self.lock:
            self.latest = message.payload

    def read(self) -> bytes | None:
        with self.lock:
            return self.latest


def retained_summary() -> bytes | None:
    """あとから購読した人に、保持のまとめが届くかを見る。"""
    got: list[bytes] = []

    def on_message(client, userdata, message) -> None:
        if message.retain:
            got.append(message.payload)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = on_message
    client.connect("mqtt", 1883)
    client.subscribe(SUMMARY, qos=1)
    client.loop_start()
    time.sleep(1.5)
    client.disconnect()
    client.loop_stop()
    return got[0] if got else None


def main(argv: list[str]) -> None:
    state, pid, log = Path(argv[0]), int(argv[1]), Path(argv[2])
    plan = read_plan(state)
    cut, water, revive = (
        next(d["id"] for d in plan["devices"] if d["role"] == role)
        for role in ("cut", "water", "revive")
    )
    watered: set[str] = set()

    board = Board()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_message = board.on_message
    client.connect("mqtt", 1883)
    client.subscribe(SUMMARY, qos=1)
    client.loop_start()

    def stopped() -> NoReturn:
        lines = log.read_text(errors="replace").splitlines()
        last = lines[-1] if lines else "何も出力していません"
        fail(
            f"watcher.py が止まりました（{last}）。"
            "python3 watcher.py で動かすと、くわしく見られます"
        )

    def wait_for(situation: str) -> None:
        want = expected(plan, watered)
        problem = f"{SUMMARY} に、まとめが届きません"
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if not alive(pid):
                stopped()
            payload = board.read()
            if payload is not None:
                got = parse(payload)
                problem = got if isinstance(got, str) else difference(got, want)
                if not problem:
                    ok(f"{situation}あと、まとめが正しくなりました")
                    return
            time.sleep(0.3)
        fail(f"{situation}あと 10 秒待っても、{problem}")

    def set_power(name: str, power: bool) -> None:
        (state / "ready").unlink(missing_ok=True)
        for device in plan["devices"]:
            if device["id"] == name:
                device["power"] = power
        write_plan(state, plan)
        deadline = time.monotonic() + 10
        while not (state / "ready").is_file() and time.monotonic() < deadline:
            time.sleep(0.2)

    wait_for("見張りを始めた")

    set_power(cut, False)
    wait_for(f"{cut} の電池が切れた")

    client.publish(f"{FARM}/{water}/command", "water", qos=1)
    watered.add(water)
    wait_for(f"{water} に水をまいた")

    set_power(revive, True)
    wait_for(f"{revive} が電池を替えて戻ってきた")

    client.disconnect()
    client.loop_stop()
    payload = retained_summary()
    if payload is None:
        fail("あとから購読すると、まとめが届きません。retain=True を付けて、保持で出してください")
    got = parse(payload)
    if isinstance(got, str) or difference(got, expected(plan, watered)):
        fail("保持で残っているまとめが、いちばん新しい様子になっていません")
    ok("まとめは保持で残り、あとから見に来た人にも届きます")


if __name__ == "__main__":
    main(sys.argv[1:])

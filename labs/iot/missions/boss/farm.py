"""ボス戦のスマート農場。温室のデバイスが、様子と土の水分を送り続ける。

python3 farm.py new 状態のフォルダ     毎回ちがう農場を作り、はじめの様子を initial.json に書く
python3 farm.py start 状態のフォルダ   前の農場を止め、はじめの様子で裏に動かし、そろうまで待つ
python3 farm.py run 状態のフォルダ     農場そのもの（start が裏で動かす）

plan.json の power を書きかえると、動いている農場がそれに合わせて電源を入れたり切ったりする。
"""

from __future__ import annotations

import json
import random
import socket
import subprocess
import sys
import time
from pathlib import Path

import paho.mqtt.client as mqtt

FARM = "lab/iot-boss/farm"
CROPS = ["tomato", "basil", "berry", "lettuce", "pepper", "mint", "melon", "carrot", "onion"]


# 温室ごとの、はじめの様子と、採点で起こす出来事（role）。dry は、水分が 30 より小さい温室
ROLES = [
    {"role": "cut", "dry": True, "power": True},
    {"role": "water", "dry": True, "power": True},
    {"role": None, "dry": False, "power": True},
    {"role": None, "dry": False, "power": True},
    {"role": "revive", "dry": True, "power": False},
    {"role": None, "dry": False, "power": False},
]


def new_plan(rng: random.Random) -> dict:
    names = [f"{crop}-{rng.randint(1, 9)}" for crop in rng.sample(CROPS, len(ROLES))]
    return {
        "devices": [
            {
                "id": name,
                "role": spec["role"],
                "moisture": float(rng.randint(15, 25) if spec["dry"] else rng.randint(45, 70)),
                "temperature": float(rng.randint(16, 26)),
                "power": spec["power"],
            }
            for name, spec in zip(names, ROLES, strict=True)
        ]
    }


def read_plan(state: Path) -> dict:
    return json.loads((state / "plan.json").read_text())


def write_plan(state: Path, plan: dict) -> None:
    temp = state / "plan.json.tmp"
    temp.write_text(json.dumps(plan, indent=2))
    temp.replace(state / "plan.json")


class Device:
    def __init__(self, spec: dict):
        self.id = spec["id"]
        self.moisture = spec["moisture"]
        self.temperature = spec["temperature"]
        self.client: mqtt.Client | None = None

    def topic(self, kind: str) -> str:
        return f"{FARM}/{self.id}/{kind}"

    def power_on(self) -> None:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        client.will_set(self.topic("status"), "offline", qos=1, retain=True)
        client.on_connect = self.on_connect
        client.on_message = self.on_message
        client.connect("mqtt", 1883, keepalive=10)
        client.loop_start()
        self.client = client

    def on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        client.publish(self.topic("status"), "online", qos=1, retain=True)
        client.subscribe(self.topic("command"), qos=1)

    def on_message(self, client, userdata, message) -> None:
        if message.payload == b"water":
            self.moisture = min(self.moisture + 35, 80.0)

    def power_off(self) -> None:
        # 電池が切れたように、あいさつ（DISCONNECT）をせずに通り道を閉じる。ブローカーが遺言を出す
        client, self.client = self.client, None
        if client is None:
            return
        client.loop_stop()
        sock = client.socket()
        if isinstance(sock, socket.socket):
            sock.shutdown(socket.SHUT_RDWR)
            sock.close()

    def send_telemetry(self) -> None:
        if self.client is None:
            return
        reading = {
            "moisture": round(self.moisture + random.uniform(-0.5, 0.5), 1),
            "temperature": round(self.temperature + random.uniform(-0.3, 0.3), 1),
        }
        self.client.publish(self.topic("telemetry"), json.dumps(reading))


def run(state: Path) -> None:
    devices = [Device(spec) for spec in read_plan(state)["devices"]]
    for device in devices:
        device.power_on()
    time.sleep(1.5)
    applied = 0.0
    while True:
        changed = (state / "plan.json").stat().st_mtime
        if changed != applied:
            applied = changed
            for device, spec in zip(devices, read_plan(state)["devices"], strict=True):
                if spec["power"] and device.client is None:
                    device.power_on()
                elif not spec["power"] and device.client is not None:
                    device.power_off()
            (state / "ready").touch()
        for device in devices:
            device.send_telemetry()
        time.sleep(1)


def start(state: Path) -> None:
    subprocess.run(["pkill", "-KILL", "-f", f"farm.py run {state}"], check=False)
    write_plan(state, json.loads((state / "initial.json").read_text()))
    (state / "ready").unlink(missing_ok=True)
    with open(state / "farm.log", "w") as log:
        process = subprocess.Popen(
            [sys.executable, __file__, "run", str(state)],
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=log,
            start_new_session=True,
        )
    deadline = time.monotonic() + 20
    while not (state / "ready").is_file():
        if process.poll() is not None or time.monotonic() > deadline:
            sys.exit(f"農場が動きませんでした。{state / 'farm.log'} を見てください")
        time.sleep(0.2)
    # 落ちたデバイスの遺言が、ブローカーに届くのを待つ
    time.sleep(1)


def main(argv: list[str]) -> None:
    command, state = argv[0], Path(argv[1])
    if command == "new":
        (state / "initial.json").write_text(json.dumps(new_plan(random.Random()), indent=2))
    elif command == "start":
        start(state)
    elif command == "run":
        run(state)


if __name__ == "__main__":
    main(sys.argv[1:])

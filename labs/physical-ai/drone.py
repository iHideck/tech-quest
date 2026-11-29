"""ドローンの高さを PID 制御で保つシミュレーター（レッスン 03）。

ドローンは地面から飛び立ち、決めた高さに浮かぼうとする。高さのセンサーの値から、
PID 制御でプロペラの推力を決める。推力には上限があり、モーターはすぐには変われない。

使い方:
  python3 drone.py --kp 20 --ki 5 --kd 8 [--mass 1.0] [--target 2.0]
  python3 drone.py --gains gains.toml --drone drone.toml [--grade]
  --no-plot を付けると、グラフを出さずに結果だけを出す
"""

from __future__ import annotations

import argparse
import math
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import kit

G = 9.8
DT = 0.01
DURATION = 10.0
MAX_THRUST = 30.0
MOTOR_LAG = 0.1
DRAG = 0.3
BAND = 0.02
GOALS = {"overshoot": 10.0, "settling": 4.0, "steady": 0.01}


@dataclass(frozen=True)
class Gains:
    kp: float
    ki: float
    kd: float


@dataclass(frozen=True)
class Drone:
    mass: float = 1.0
    target: float = 2.0


@dataclass(frozen=True)
class Flight:
    times: list[float]
    heights: list[float]
    thrusts: list[float]


@dataclass(frozen=True)
class Scores:
    overshoot: float
    settling: float
    steady: float

    def passed(self) -> dict[str, bool]:
        return {
            "overshoot": self.overshoot <= GOALS["overshoot"],
            "settling": self.settling <= GOALS["settling"],
            "steady": self.steady <= GOALS["steady"],
        }


class PID:
    """誤差の今（P）・積み重ね（I）・変わる速さ（D）に、それぞれゲインを掛けて足す。"""

    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = 0.0
        self.previous = None

    def update(self, error):
        self.integral += error * DT
        change = 0.0 if self.previous is None else (error - self.previous) / DT
        self.previous = error
        return self.kp * error + self.ki * self.integral + self.kd * change


def fly(drone: Drone, gains: Gains) -> Flight:
    height = speed = thrust = 0.0
    pid = PID(gains.kp, gains.ki, gains.kd)
    times, heights, thrusts = [], [], []
    for step in range(round(DURATION / DT) + 1):
        times.append(step * DT)
        heights.append(height)
        thrusts.append(thrust)
        command = min(max(pid.update(drone.target - height), 0.0), MAX_THRUST)
        thrust += (command - thrust) * DT / MOTOR_LAG
        accel = (thrust - DRAG * speed) / drone.mass - G
        speed += accel * DT
        height += speed * DT
        if height <= 0:
            height, speed = 0.0, max(speed, 0.0)
    return Flight(times, heights, thrusts)


def score(flight: Flight, drone: Drone) -> Scores:
    peak = max(flight.heights)
    overshoot = max(0.0, peak - drone.target) / drone.target * 100
    outside = [
        t
        for t, h in zip(flight.times, flight.heights, strict=True)
        if abs(h - drone.target) > BAND * drone.target
    ]
    settling = math.inf if outside and outside[-1] >= flight.times[-1] else (outside or [0])[-1]
    last = [h for t, h in zip(flight.times, flight.heights, strict=True) if t > DURATION - 1]
    steady = abs(drone.target - sum(last) / len(last))
    return Scores(overshoot, settling, steady)


def report(scores: Scores) -> None:
    rows = [
        ("行き過ぎ", f"{scores.overshoot:.1f} %", f"{GOALS['overshoot']:g} % 以下", "overshoot"),
        (
            "落ち着くまでの時間",
            seconds(scores.settling),
            f"{GOALS['settling']:g} 秒以下",
            "settling",
        ),
        ("残る誤差", f"{scores.steady:.3f} m", f"{GOALS['steady']:g} m 以下", "steady"),
    ]
    passed = scores.passed()
    for name, value, goal, key in rows:
        print(f"{'✅' if passed[key] else '❌'} {name}: {value}（目標 {goal}）")


def seconds(value: float) -> str:
    return "落ち着かない" if math.isinf(value) else f"{value:.2f} 秒"


def plot(flight: Flight, drone: Drone, gains: Gains) -> None:
    every = 5
    times = flight.times[::every]
    title = f"ドローンの高さ（kp={gains.kp:g}  ki={gains.ki:g}  kd={gains.kd:g}）"
    series = [
        (times, [drone.target] * len(times), "-", "目標の高さ", True),
        (times, flight.heights[::every], "o", "高さ", True),
    ]
    top = max(drone.target * 1.6, max(flight.heights) * 1.05)
    kit.chart(title, series, "時間 [秒]", ylim=(0, round(top, 1)), xticks=[0, 2, 4, 6, 8, 10])


def read_toml(path: str) -> dict:
    with kit.blame(path):
        return tomllib.loads(Path(path).expanduser().read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ドローンの高さを PID 制御で保つシミュレーター")
    parser.add_argument("--kp", type=float, default=0.0, help="P のゲイン（今の誤差）")
    parser.add_argument("--ki", type=float, default=0.0, help="I のゲイン（誤差の積み重ね）")
    parser.add_argument("--kd", type=float, default=0.0, help="D のゲイン（誤差の変わる速さ）")
    parser.add_argument("--mass", type=float, default=Drone.mass, help="重さ [kg]")
    parser.add_argument("--target", type=float, default=Drone.target, help="目標の高さ [m]")
    parser.add_argument("--gains", help="kp・ki・kd を書いた TOML のファイル")
    parser.add_argument("--drone", help="mass・target を書いた TOML のファイル")
    parser.add_argument("--grade", action="store_true", help="3 つの目標を満たすかを採点する")
    parser.add_argument("--no-plot", action="store_true", help="グラフを出さず、結果だけを出す")
    args = parser.parse_args(argv)

    values = {"kp": args.kp, "ki": args.ki, "kd": args.kd}
    if args.gains:
        values |= read_toml(args.gains)
    drone_values = {"mass": args.mass, "target": args.target}
    if args.drone:
        drone_values |= read_toml(args.drone)
    try:
        gains = Gains(*(float(values[key]) for key in ("kp", "ki", "kd")))
        drone = Drone(float(drone_values["mass"]), float(drone_values["target"]))
    except (KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"❌ ゲインか、ドローンの値が読めません: {error}") from None

    flight = fly(drone, gains)
    scores = score(flight, drone)
    if not (args.grade or args.no_plot):
        plot(flight, drone, gains)
    print(f"重さ {drone.mass:g} kg のドローンを、高さ {drone.target:g} m に浮かべる")
    report(scores)
    if args.grade:
        return 0 if all(scores.passed().values()) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""壁までの距離を測るセンサーのシミュレーター（レッスン 02）。

ロボットが壁に近づいたり離れたりする 20 秒の間、前に付けた距離センサーで、
壁までの距離を 1 秒に 10 回測る。測った値には、ノイズとかたよりがある。

使い方:
  python3 rangefinder.py plot              本当の距離と、測った値のグラフ
  python3 rangefinder.py record            測った値を CSV で出す
  python3 rangefinder.py calib             壁からちょうど 1.000 m の所で 500 回測る
  python3 rangefinder.py run <フィルター.py>  フィルターを通した値のグラフと誤差（RMSE）
  python3 rangefinder.py run <フィルター.py> --grade N,N,...  いくつもの走りで採点する
"""

from __future__ import annotations

import argparse
import math
import random
import sys
from dataclasses import dataclass

import kit

DT = 0.1
STEPS = 200


@dataclass(frozen=True)
class Sensor:
    bias: float = 0.10
    noise: float = 0.10
    speed_noise: float = 0.05


@dataclass(frozen=True)
class Sample:
    time: float
    distance: float
    reading: float
    speed: float


def trip(seed: int) -> list[tuple[float, float]]:
    """壁までの本当の距離と、その変わる速さ（遠ざかる向きが正）を、0.1 秒ごとに作る。"""
    rng = random.Random(seed)
    distance = rng.uniform(1.6, 2.4)
    plan: list[float] = []
    while len(plan) < STEPS:
        plan += [0.0] * rng.randint(10, 25)
        target = rng.uniform(0.4, 2.6)
        speed = rng.uniform(0.15, 0.3)
        travel = target - (distance + sum(plan) * DT)
        moves = max(1, round(abs(travel) / (speed * DT)))
        plan += [math.copysign(speed, travel)] * moves
    path = []
    for speed in plan[:STEPS]:
        path.append((distance, speed))
        distance += speed * DT
    return path


def measure(seed: int, sensor: Sensor) -> list[Sample]:
    rng = random.Random(seed * 7919 + 1)
    return [
        Sample(
            round(step * DT, 1),
            distance,
            distance + sensor.bias + rng.gauss(0, sensor.noise),
            speed + rng.gauss(0, sensor.speed_noise),
        )
        for step, (distance, speed) in enumerate(trip(seed))
    ]


def calibrate(seed: int, sensor: Sensor, count: int) -> list[float]:
    rng = random.Random(seed * 104729 + 3)
    return [1.0 + sensor.bias + rng.gauss(0, sensor.noise) for _ in range(count)]


def rmse(estimates: list[float], samples: list[Sample]) -> float:
    errors = [(e - s.distance) ** 2 for e, s in zip(estimates, samples, strict=True)]
    return math.sqrt(sum(errors) / len(errors))


def apply(make_filter, samples: list[Sample]) -> list[float]:
    """フィルターに、測った値を 1 回ずつ渡す。ロボットと同じく、先の値は渡さない。"""
    smoother = make_filter()
    estimates = []
    for sample in samples:
        value = smoother.update(sample.reading, sample.speed)
        if not isinstance(value, int | float) or not math.isfinite(value):
            raise ValueError(f"update が数でない値 {value!r} を返しました")
        estimates.append(float(value))
    return estimates


def plot(samples: list[Sample], estimates: list[float] | None, title: str) -> None:
    times = [s.time for s in samples]
    series = [
        (times, [s.reading for s in samples], "x", "測った値", False),
        (times, [s.distance for s in samples], ".", "本当の距離", True),
    ]
    if estimates:
        series.append((times, estimates, "o", "フィルター", True))
    kit.chart(title, series, "時間 [秒]", xticks=[0, 5, 10, 15, 20], size=(72, 22))


def grade(make_filter, sensor: Sensor, seeds: list[int], goal: float) -> int:
    errors = []
    for number, seed in enumerate(seeds, start=1):
        samples = measure(seed, sensor)
        errors.append(rmse(apply(make_filter, samples), samples))
        print(f"走り {number}（--seed {seed}）: 誤差（RMSE）{errors[-1]:.3f} m")
    average = sum(errors) / len(errors)
    mark = "✅" if average < goal else "❌"
    print(f"\n{mark} {len(seeds)} 回の平均: {average:.3f} m（目標は {goal} m より小さく）")
    return 0 if average < goal else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="壁までの距離を測るセンサーのシミュレーター")
    parser.add_argument("command", choices=["plot", "record", "calib", "run"])
    parser.add_argument("filter", nargs="?", help="Filter クラスを書いた Python のファイル")
    parser.add_argument("--seed", type=int, default=1, help="走り方とノイズを決める種")
    parser.add_argument("--bias", type=float, default=Sensor.bias, help="かたより [m]")
    parser.add_argument("--noise", type=float, default=Sensor.noise, help="ばらつき [m]")
    parser.add_argument("--count", type=int, default=500, help="calib で測る回数")
    parser.add_argument("--grade", help="採点に使う種（カンマ区切り）")
    parser.add_argument("--goal", type=float, default=0.04, help="採点で合格とする RMSE [m]")
    parser.add_argument("--no-plot", action="store_true", help="グラフを出さず、誤差だけを出す")
    args = parser.parse_args(argv)
    sensor = Sensor(args.bias, args.noise)
    samples = measure(args.seed, sensor)
    raw = rmse([s.reading for s in samples], samples)

    if args.command == "calib":
        for value in calibrate(args.seed, sensor, args.count):
            print(f"{value:.3f}")
    elif args.command == "record":
        print("time,distance,reading,speed")
        for s in samples:
            print(f"{s.time:.1f},{s.distance:.3f},{s.reading:.3f},{s.speed:.3f}")
    elif args.command == "plot":
        plot(samples, None, "壁までの距離")
        print(f"そのまま使ったときの誤差（RMSE）: {raw:.3f} m")
    else:
        if not args.filter:
            parser.error("run には、フィルターのファイルを付けてください")
        (make_filter,) = kit.load(args.filter, "Filter")
        with kit.blame(args.filter):
            if args.grade:
                seeds = [int(seed) for seed in args.grade.split(",")]
                return grade(make_filter, sensor, seeds, args.goal)
            estimates = apply(make_filter, samples)
            if not args.no_plot:
                plot(samples, estimates, "フィルターを通した距離")
            error = rmse(estimates, samples)
            print(f"誤差（RMSE）: そのまま {raw:.3f} m → フィルター {error:.3f} m")
    return 0


if __name__ == "__main__":
    sys.exit(main())

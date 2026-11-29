"""物理シミュレーターの MuJoCo で、振り子をゆらす（レッスン 05）。

使い方:
  python3 pendulum.py                    振り子の角度のグラフと、ゆれる周期
  python3 pendulum.py --randomize 5      長さとねばりを少しずつ変えた振り子を 5 つ動かす
  python3 pendulum.py --png 画像.png      画面なしで、振り子の絵を PNG に描く
"""

from __future__ import annotations

import argparse
import math
import random
import sys

import kit

DURATION = 6.0
START_ANGLE = 30.0
MODEL = """
<mujoco model="pendulum">
  <option timestep="0.002" gravity="0 0 -9.8">
    <flag contact="disable"/>
  </option>
  <visual><global offwidth="320" offheight="240"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="1 1 1" rgb2="0.75 0.82 0.95"
             width="64" height="64"/>
  </asset>
  <worldbody>
    <light pos="0 -2 2" dir="0 1 -1"/>
    <geom type="box" pos="0 0 0.03" size="0.3 0.05 0.03" rgba="0.4 0.4 0.45 1"/>
    <body name="arm">
      <joint name="hinge" type="hinge" axis="0 1 0" damping="{damping}"/>
      <geom type="capsule" fromto="0 0 0 0 0 -{length}" size="0.01" mass="0.001"
            rgba="0.3 0.3 0.3 1"/>
      <geom type="sphere" pos="0 0 -{length}" size="0.06" mass="1" rgba="0.15 0.4 0.9 1"/>
    </body>
    <camera name="side" pos="0 -2.6 -0.55" xyaxes="1 0 0 0 0 1"/>
  </worldbody>
</mujoco>
"""


def build(length: float, damping: float):
    import mujoco

    model = mujoco.MjModel.from_xml_string(MODEL.format(length=length, damping=damping))
    data = mujoco.MjData(model)
    data.qpos[0] = math.radians(START_ANGLE)
    return mujoco, model, data


def swing(length: float, damping: float) -> tuple[list[float], list[float]]:
    """6 秒ゆらして、0.05 秒ごとの角度 [度] を返す。"""
    mujoco, model, data = build(length, damping)
    times, angles = [], []
    every = round(0.05 / model.opt.timestep)
    for step in range(round(DURATION / model.opt.timestep) + 1):
        if step % every == 0:
            times.append(round(data.time, 2))
            angles.append(math.degrees(data.qpos[0]))
        mujoco.mj_step(model, data)
    return times, angles


def period(times: list[float], angles: list[float]) -> float:
    """角度が、マイナスからプラスへ 0 を横切る間かくの平均。"""
    ups = [
        t0 + (t1 - t0) * -a0 / (a1 - a0)
        for t0, t1, a0, a1 in zip(times, times[1:], angles, angles[1:], strict=False)
        if a0 < 0 <= a1
    ]
    gaps = [b - a for a, b in zip(ups, ups[1:], strict=False)]
    return sum(gaps) / len(gaps) if gaps else math.nan


def render(path: str, length: float, damping: float) -> None:
    from PIL import Image

    mujoco, model, data = build(length, damping)
    mujoco.mj_forward(model, data)
    renderer = mujoco.Renderer(model, height=240, width=320)
    try:
        renderer.update_scene(data, camera="side")
        Image.fromarray(renderer.render()).save(path)
    finally:
        renderer.close()
    print(f"{path} に、振り子の絵を描きました（幅 320 × 高さ 240）")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MuJoCo で振り子をゆらす")
    parser.add_argument("--length", type=float, default=1.0, help="ひもの長さ [m]")
    parser.add_argument("--damping", type=float, default=0.02, help="ねばり（ゆれを止める強さ）")
    parser.add_argument("--randomize", type=int, help="長さとねばりを変えた振り子の数")
    parser.add_argument("--seed", type=int, default=1, help="--randomize の乱数の種")
    parser.add_argument("--png", help="振り子の絵を描く PNG のファイル")
    args = parser.parse_args(argv)

    if args.png:
        render(args.png, args.length, args.damping)
        return 0
    if args.randomize:
        rng = random.Random(args.seed)
        print("長さ [m]  ねばり  周期 [秒]  6 秒後のふれ幅 [度]")
        for _ in range(args.randomize):
            length, damping = rng.uniform(0.8, 1.2), rng.uniform(0.0, 0.1)
            times, angles = swing(length, damping)
            width = max(abs(a) for a in angles[-40:])
            print(
                f"  {length:.2f}     {damping:.3f}   {period(times, angles):.2f}       {width:.1f}"
            )
        return 0
    times, angles = swing(args.length, args.damping)
    title = f"振り子の角度（長さ {args.length:g} m・ねばり {args.damping:g}）"
    kit.chart(title, [(times, angles, "o", "角度 [度]", True)], "時間 [秒]", size=(72, 18))
    ideal = 2 * math.pi * math.sqrt(args.length / 9.8)
    print(f"ゆれる周期: {period(times, angles):.2f} 秒（式 2π√(長さ ÷ 9.8) では {ideal:.2f} 秒）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

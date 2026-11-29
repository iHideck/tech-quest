#!/usr/bin/python3
"""ミッション linux-04 の 1 つの仕事。setup.sh が、名前を変えて 5 つ起こす。

ROLE=runaway のものだけが、CPU を食い続け、TERM を受けても止まらない。
CPU は 0.15 秒回して 0.35 秒休むので、1 つのコアの 3 割ほどしか使わない。
放っておかれても 30 分で止まり、TIRED_MARK のファイルを残す。
"""

import os
import signal
import sys
import time
from pathlib import Path

name = Path(sys.argv[0]).name
print(f"{name}: 仕事を始めました", flush=True)

if os.environ.get("ROLE") != "runaway":
    while True:
        time.sleep(60)


def refuse(signum: int, frame: object) -> None:
    print(f"{name}: TERM を受けたので片付けています…が、終わりません", flush=True)


signal.signal(signal.SIGTERM, refuse)
give_up = time.monotonic() + 30 * 60
while time.monotonic() < give_up:
    start = time.monotonic()
    while time.monotonic() - start < 0.15:
        pass
    time.sleep(0.35)
Path(os.environ["TIRED_MARK"]).touch()
print(f"{name}: 30 分たったので、ひとりでに止まりました", flush=True)

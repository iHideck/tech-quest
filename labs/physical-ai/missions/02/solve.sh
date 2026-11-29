#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cat >"$WORK_DIR/filter.py" <<'PY'
import statistics
from pathlib import Path

# 1.000 m の壁を測った値から、かたよりとばらつきを出す
CALIB = [float(v) for v in Path(__file__).with_name("calib.csv").read_text().split()]
BIAS = statistics.mean(CALIB) - 1.000
R = statistics.variance(CALIB)
DT = 0.1
Q = (0.05 * DT) ** 2


class Filter:
    def __init__(self):
        self.x = None
        self.p = None

    def update(self, z, speed):
        z = z - BIAS
        if self.x is None:
            self.x, self.p = z, R
            return self.x
        self.x += speed * DT
        self.p += Q
        k = self.p / (self.p + R)
        self.x += k * (z - self.x)
        self.p *= 1 - k
        return self.x
PY

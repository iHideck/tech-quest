#!/usr/bin/env bash
# かたよりの分からない距離センサーを作り、校正のデータとフィルターのひな形を置く。
# かたよりと採点の走りは、毎回変わる
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

reset_workdir
secret="/var/lib/lab/$MISSION_ID"
rm -rf "$secret"
install -d -m 700 "$secret"
python3 - "$secret" <<'PY'
import random
import sys
from pathlib import Path

secret = Path(sys.argv[1])
rng = random.SystemRandom()
bias = rng.choice([-1, 1]) * rng.uniform(0.16, 0.26)
(secret / "bias").write_text(f"{bias:.3f}\n")
seeds = ",".join(str(rng.randint(1000, 99999)) for _ in range(5))
(secret / "seeds").write_text(seeds + "\n")
PY
python3 "$LABS_DIR/physical-ai/rangefinder.py" calib --bias "$(cat "$secret/bias")" \
  --seed "$(shuf -i 1000-99999 -n 1)" >"$WORK_DIR/calib.csv"

cat >"$WORK_DIR/filter.py" <<'PY'
class Filter:
    def __init__(self):
        pass

    def update(self, z, speed):
        # z: 距離センサーが測った値 [m]
        # speed: 車輪から出した、壁までの距離が増える速さ [m/s]（近づくときはマイナス）
        # 返す値: 壁までの距離の見積もり [m]
        return z
PY
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"

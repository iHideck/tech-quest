#!/usr/bin/env bash
# かたよりの分からない距離センサーと、毎回ちがう 2 つの倉庫を用意し、
# まちがいの残った robot.py を置く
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
bias = rng.choice([-1, 1]) * rng.uniform(0.2, 0.35)
(secret / "bias").write_text(f"{bias:.3f}\n")
seeds = ",".join(str(rng.randint(1000, 99999)) for _ in range(2))
(secret / "seeds").write_text(seeds + "\n")
PY
python3 "$LABS_DIR/physical-ai/rangefinder.py" calib --bias "$(cat "$secret/bias")" --noise 0.08 \
  --seed "$(shuf -i 1000-99999 -n 1)" >"$WORK_DIR/calib.csv"
cp "$MISSION_DIR/robot.py" "$WORK_DIR/robot.py"
chown -R "$LAB_USER:$LAB_USER" "$WORK_DIR"

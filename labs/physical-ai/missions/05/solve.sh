#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cat >"$WORK_DIR/reward.py" <<'PY'
def reward(event):
    if event == "goal":
        return 10
    if event == "hole":
        return -100  # 落ちたら、とても大きな罰
    return -1
PY

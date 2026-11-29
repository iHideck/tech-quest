#!/usr/bin/env bash
# shellcheck source=lab/lib/mission.sh
source "$LAB_LIB/mission.sh"

cat >"$WORK_DIR/brain.py" <<'PY'
def decide(sensors):
    # 右手を壁に付けたまま歩く。右 → 前 → 左 の順に、空いている向きを探す
    if sensors["right"] > 0:
        return "right"
    if sensors["front"] > 0:
        return "forward"
    if sensors["left"] > 0:
        return "left"
    return "back"
PY
